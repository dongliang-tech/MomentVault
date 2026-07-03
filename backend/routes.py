import os
import uuid
import shutil
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, Header
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from PIL import Image
import mimetypes

from database import get_db
from models import Category, MediaItem, Tag, media_tags
from config import (
    UPLOAD_DIR, PHOTOS_DIR, VIDEOS_DIR, COVERS_DIR, THUMBNAILS_DIR,
    ALLOWED_IMAGE_EXTENSIONS, ALLOWED_VIDEO_EXTENSIONS,
    MAX_IMAGE_SIZE, MAX_VIDEO_SIZE,
    ADMIN_USERNAME, ADMIN_PASSWORD, SECRET_KEY,
)

router = APIRouter(prefix="/api", tags=["media"])


def ensure_dirs():
    for d in [PHOTOS_DIR, VIDEOS_DIR, COVERS_DIR, THUMBNAILS_DIR]:
        d.mkdir(parents=True, exist_ok=True)


# ===== Auth =====

import jwt as pyjwt
from datetime import datetime, timedelta
import time
from collections import defaultdict

# Brute-force protection
LOGIN_FAILURES = defaultdict(list)  # key -> [timestamps]
LOCKOUT_DURATION = 300  # 5 minutes in seconds
MAX_FAILURES = 5  # lock after 5 failures

# Album password cache: category_id -> {"password": str, "expires_at": float}
ALBUM_TOKEN_CACHE = {}
ALBUM_TOKEN_TTL = 30 * 60  # 30 minutes


def _cleanup_failures(key: str):
    """Remove entries older than lockout duration."""
    now = time.time()
    LOGIN_FAILURES[key] = [t for t in LOGIN_FAILURES[key] if now - t < LOCKOUT_DURATION]


def _is_locked(key: str) -> bool:
    _cleanup_failures(key)
    return len(LOGIN_FAILURES[key]) >= MAX_FAILURES


def _record_failure(key: str):
    LOGIN_FAILURES[key].append(time.time())


def _check_album_cache(category_id: int, password: str) -> bool:
    """Check if the given password matches the cached album token."""
    key = f"album:{category_id}"
    entry = ALBUM_TOKEN_CACHE.get(key)
    if entry and entry["expires_at"] > time.time() and entry["password"] == password:
        return True
    return False


def _set_album_cache(category_id: int, password: str):
    """Cache the correct password so it's remembered for ALBUM_TOKEN_TTL."""
    key = f"album:{category_id}"
    ALBUM_TOKEN_CACHE[key] = {
        "password": password,
        "expires_at": time.time() + ALBUM_TOKEN_TTL,
    }


def create_token():
    payload = {
        "sub": ADMIN_USERNAME,
        "exp": datetime.utcnow() + timedelta(days=7),
        "iat": datetime.utcnow(),
    }
    return pyjwt.encode(payload, SECRET_KEY, algorithm="HS256")


def verify_token(token: str) -> bool:
    try:
        payload = pyjwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload.get("sub") == ADMIN_USERNAME
    except Exception:
        return False


def require_auth(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")
    # Support "Bearer <token>" or raw token
    token = authorization.replace("Bearer ", "") if authorization.startswith("Bearer ") else authorization
    if not verify_token(token):
        raise HTTPException(status_code=401, detail="Invalid token")
    return True


@router.post("/auth/login")
def login(username: str = Form(...), password: str = Form(...)):
    lock_key = f"login:{username}"
    if _is_locked(lock_key):
        raise HTTPException(status_code=429, detail="账号已被锁定，请5分钟后再试")
    if username != ADMIN_USERNAME or password != ADMIN_PASSWORD:
        _record_failure(lock_key)
        remaining = MAX_FAILURES - len(LOGIN_FAILURES[lock_key])
        detail = f"用户名或密码错误，还剩 {remaining} 次机会" if remaining > 0 else "密码错误次数过多，账号已锁定，请5分钟后再试"
        raise HTTPException(status_code=401, detail=detail)
    # Success - clear failures
    LOGIN_FAILURES[lock_key] = []
    token = create_token()
    return {"token": token, "username": username}


@router.get("/auth/verify")
def check_auth(auth: bool = Depends(require_auth)):
    return {"valid": True}


def generate_filename(original: str) -> str:
    ext = Path(original).suffix.lower()
    return f"{uuid.uuid4().hex}{ext}"


def create_thumbnail(image_path: Path, thumb_path: Path, size=(600, 600)):
    try:
        img = Image.open(image_path)
        # Fix EXIF rotation before processing
        try:
            from PIL import ImageOps
            img = ImageOps.exif_transpose(img)
        except Exception:
            pass
        img.thumbnail(size, Image.LANCZOS)
        # If PNG with transparency, convert to RGB
        if img.mode in ('RGBA', 'LA', 'P'):
            bg = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            bg.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            img = bg
        img.save(thumb_path, "JPEG", quality=92)
        return True
    except Exception as e:
        print(f"Thumbnail creation failed: {e}")
        return False


def get_video_thumbnail(video_path: Path, thumb_path: Path):
    """Try to create a video thumbnail using moviepy"""
    try:
        from moviepy.video.io.VideoFileClip import VideoFileClip
        clip = VideoFileClip(str(video_path))
        duration = clip.duration
        # Take frame at 1 second or midpoint
        t = min(1.0, duration / 2)
        frame = clip.get_frame(t)
        clip.close()

        img = Image.fromarray(frame)
        img.thumbnail((300, 300), Image.LANCZOS)
        img.save(thumb_path, "JPEG", quality=85)
        return True
    except Exception as e:
        print(f"Video thumbnail creation failed: {e}")
        return False


# ===== Category APIs =====

@router.get("/categories")
def list_categories(password: Optional[str] = Query(None), db: Session = Depends(get_db)):
    categories = db.query(Category).order_by(Category.sort_order, Category.name).all()
    result = []
    for cat in categories:
        d = cat.to_dict()
        d["media_count"] = db.query(func.count(MediaItem.id)).filter(
            MediaItem.category_id == cat.id
        ).scalar()
        # If album and wrong password -> hide content
        d["is_locked"] = cat.is_album and cat.password is not None and not (
            password and (password == cat.password or _check_album_cache(cat.id, password))
        )
        # Hide auto-filled cover for locked albums, but keep custom covers
        if d["is_locked"] and not cat.cover_url:
            d["cover_url"] = None
        elif not d["cover_url"] and d["media_count"] > 0:
            first = db.query(MediaItem).filter(
                MediaItem.category_id == cat.id
            ).order_by(MediaItem.created_at.desc()).first()
            if first and first.thumbnail_path:
                d["cover_url"] = first.thumbnail_path
        result.append(d)
    return {"categories": result}


@router.get("/categories/{category_id}")
def get_category(
    category_id: int,
    password: Optional[str] = Query(None),
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    d = cat.to_dict()
    d["media_count"] = db.query(func.count(MediaItem.id)).filter(
        MediaItem.category_id == cat.id
    ).scalar()
    # Auto-fill cover from first media item if not set
    if not d["cover_url"] and d["media_count"] > 0:
        first = db.query(MediaItem).filter(
            MediaItem.category_id == cat.id
        ).order_by(MediaItem.created_at.desc()).first()
        if first and first.thumbnail_path:
            d["cover_url"] = first.thumbnail_path
    # Admin access: skip password check if authenticated
    is_admin = False
    if authorization:
        token = authorization.replace("Bearer ", "") if authorization.startswith("Bearer ") else authorization
        is_admin = verify_token(token)
    if is_admin:
        return d
    # Check password for album
    if cat.is_album and cat.password:
        # 1. 先检查缓存
        if password and _check_album_cache(category_id, password):
            return d
        # 2. 再检查密码本身
        if password and password == cat.password:
            _set_album_cache(category_id, password)
            lock_key = f"album_pwd:{category_id}"
            LOGIN_FAILURES[lock_key] = []
            return d
        # 3. 密码错误或未提供
        if password is not None:
            lock_key = f"album_pwd:{category_id}"
            _record_failure(lock_key)
            if _is_locked(lock_key):
                now = time.time()
                _cleanup_failures(lock_key)
                oldest_time = LOGIN_FAILURES[lock_key][0]
                remaining = int(LOCKOUT_DURATION - (now - oldest_time))
                if remaining < 0:
                    remaining = 0
                raise HTTPException(
                    status_code=429,
                    detail=f"密码错误次数过多，请 {remaining} 秒后再试",
                )
            remaining = max(0, MAX_FAILURES - len(LOGIN_FAILURES[lock_key]))
            raise HTTPException(status_code=403, detail=f"密码错误，还剩 {remaining} 次机会")
        raise HTTPException(status_code=403, detail="需要密码才能查看此相册")
    return d


@router.post("/categories")
def create_category(
    name: str = Form(...),
    description: Optional[str] = Form(None),
    sort_order: int = Form(0),
    is_album: bool = Form(False),
    password: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    _: bool = Depends(require_auth),
):
    cat = Category(
        name=name,
        description=description,
        sort_order=sort_order,
        is_album=is_album,
        password=password,
    )
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat.to_dict()


@router.put("/categories/{category_id}")
def update_category(
    category_id: int,
    name: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    sort_order: Optional[int] = Form(None),
    is_album: Optional[bool] = Form(None),
    password: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    _: bool = Depends(require_auth),
):
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    if name is not None:
        cat.name = name
    if description is not None:
        cat.description = description
    if sort_order is not None:
        cat.sort_order = sort_order
    if is_album is not None:
        cat.is_album = is_album
    if password is not None:
        cat.password = password if password else None
    elif is_album is False:
        cat.password = None
    db.commit()
    db.refresh(cat)
    return cat.to_dict()


@router.delete("/categories/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db), _: bool = Depends(require_auth)):
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    db.delete(cat)
    db.commit()
    return {"message": "Category deleted"}


@router.post("/categories/{category_id}/cover")
async def upload_category_cover(category_id: int, file: UploadFile = File(...), db: Session = Depends(get_db), _: bool = Depends(require_auth)):
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Invalid image format")
    ensure_dirs()

    filename = f"cover_{category_id}_{uuid.uuid4().hex}{ext}"
    filepath = COVERS_DIR / filename
    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)

    # Delete old cover if exists
    if cat.cover_url:
        old_path = COVERS_DIR / Path(cat.cover_url).name
        if old_path.exists():
            old_path.unlink()

    cat.cover_url = f"/uploads/covers/{filename}"
    db.commit()
    db.refresh(cat)
    return {"cover_url": cat.cover_url}


# ===== Media APIs =====

@router.get("/media/download")
def download_media(ids: str = Query(...), db: Session = Depends(get_db)):
    import io
    import zipfile

    id_list = [int(x) for x in ids.split(",") if x.strip()]
    items = db.query(MediaItem).filter(MediaItem.id.in_(id_list)).all()

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for item in items:
            file_path = UPLOAD_DIR / item.file_path.lstrip("/uploads/")
            if file_path.exists():
                arcname = f"{item.title or item.original_filename}{Path(item.file_path).suffix}"
                zf.write(file_path, arcname)

    zip_buffer.seek(0)
    from fastapi.responses import StreamingResponse
    return StreamingResponse(
        iter([zip_buffer.getvalue()]),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="images_{len(items)}.zip"'},
    )


@router.get("/media")
def list_media(
    category_id: Optional[int] = Query(None),
    media_type: Optional[str] = Query(None),
    is_favorite: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    tag_ids: Optional[str] = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    password: Optional[str] = Query(None),
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    query = db.query(MediaItem)

    # Admin access: skip password check
    is_admin = False
    if authorization:
        token = authorization.replace("Bearer ", "") if authorization.startswith("Bearer ") else authorization
        is_admin = verify_token(token)

    if category_id is not None:
        cat = db.query(Category).filter(Category.id == category_id).first()
        if cat and cat.is_album and cat.password:
            if not is_admin:
                if not (password and _check_album_cache(category_id, password)):
                    if password != cat.password:
                        raise HTTPException(status_code=403, detail="需要密码才能查看此相册的内容")
                    _set_album_cache(category_id, password)
        query = query.filter(MediaItem.category_id == category_id)
    else:
        # Public listing (no category filter) — exclude media from locked albums
        if not is_admin:
            locked_cat_ids = [
                c.id for c in db.query(Category).filter(
                    Category.is_album == True, Category.password.isnot(None)
                ).all()
            ]
            if locked_cat_ids:
                query = query.filter(
                    MediaItem.category_id.notin_(locked_cat_ids) | MediaItem.category_id.is_(None)
                )
    if media_type:
        query = query.filter(MediaItem.media_type == media_type)
    if is_favorite is not None:
        query = query.filter(MediaItem.is_favorite == is_favorite)
    if search:
        query = query.filter(
            MediaItem.title.ilike(f"%{search}%") |
            MediaItem.original_filename.ilike(f"%{search}%") |
            MediaItem.description.ilike(f"%{search}%")
        )
    if tag_ids:
        id_list = [int(x) for x in tag_ids.split(",") if x.strip()]
        if id_list:
            query = query.filter(
                MediaItem.tags.any(Tag.id.in_(id_list))
            )

    # Sort
    sort_col = getattr(MediaItem, sort_by, MediaItem.created_at)
    if sort_order == "asc":
        query = query.order_by(sort_col.asc())
    else:
        query = query.order_by(sort_col.desc())

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return {
        "items": [item.to_dict() for item in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }


@router.get("/media/{media_id}")
def get_media(media_id: int, db: Session = Depends(get_db)):
    item = db.query(MediaItem).filter(MediaItem.id == media_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Media not found")
    return item.to_dict()


@router.post("/media/upload")
async def upload_media(
    category_id: Optional[int] = Form(None),
    title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
    _: bool = Depends(require_auth),
):
    ensure_dirs()
    uploaded = []

    for file in files:
        ext = Path(file.filename).suffix.lower()
        is_image = ext in ALLOWED_IMAGE_EXTENSIONS
        is_video = ext in ALLOWED_VIDEO_EXTENSIONS

        if not is_image and not is_video:
            continue

        media_type = "image" if is_image else "video"
        content = await file.read()

        # File size check
        if is_image and len(content) > MAX_IMAGE_SIZE:
            continue
        if is_video and len(content) > MAX_VIDEO_SIZE:
            continue

        new_filename = generate_filename(file.filename)
        sub_dir = PHOTOS_DIR if is_image else VIDEOS_DIR
        filepath = sub_dir / new_filename

        with open(filepath, "wb") as f:
            f.write(content)

        # Create thumbnail
        thumb_filename = f"thumb_{new_filename}.jpg"
        thumb_path = THUMBNAILS_DIR / thumb_filename
        width = height = duration = None

        if is_image:
            # Fix EXIF rotation on the original file BEFORE creating thumbnail
            try:
                from PIL import ImageOps
                fixed = Image.open(filepath)
                fixed = ImageOps.exif_transpose(fixed)
                if fixed.mode in ('RGBA', 'LA', 'P'):
                    bg = Image.new('RGB', fixed.size, (255, 255, 255))
                    if fixed.mode == 'P':
                        fixed = fixed.convert('RGBA')
                    bg.paste(fixed, mask=fixed.split()[-1] if fixed.mode == 'RGBA' else None)
                    fixed = bg
                fixed.save(filepath, "JPEG", quality=95)
                width, height = fixed.size
            except Exception as e:
                print(f"EXIF fix failed: {e}")
                try:
                    img = Image.open(filepath)
                    width, height = img.size
                except:
                    pass

            create_thumbnail(filepath, thumb_path)
        else:
            get_video_thumbnail(filepath, thumb_path)
            try:
                from moviepy.video.io.VideoFileClip import VideoFileClip
                clip = VideoFileClip(str(filepath))
                duration = int(clip.duration)
                width, height = clip.size if hasattr(clip, 'size') else (None, None)
                clip.close()
            except:
                pass

        mime_type, _ = mimetypes.guess_type(file.filename)
        file_size = len(content)

        item = MediaItem(
            category_id=category_id,
            filename=new_filename,
            original_filename=file.filename,
            file_path=f"/uploads/{'photos' if is_image else 'videos'}/{new_filename}",
            thumbnail_path=f"/uploads/thumbnails/{thumb_filename}",
            media_type=media_type,
            mime_type=mime_type,
            file_size=file_size,
            width=width,
            height=height,
            duration=duration,
            title=title or Path(file.filename).stem,
            description=description,
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        uploaded.append(item.to_dict())

    return {"uploaded": uploaded, "count": len(uploaded)}


@router.put("/media/batch")
def batch_update_media(
    ids: list[int] = Form(...),
    title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    category_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
    _: bool = Depends(require_auth),
):
    items = db.query(MediaItem).filter(MediaItem.id.in_(ids)).all()
    for item in items:
        if title is not None:
            item.title = title
        if description is not None:
            item.description = description
        if category_id is not None:
            item.category_id = category_id if category_id > 0 else None
    db.commit()
    return {"message": f"{len(items)} items updated", "count": len(items)}


@router.put("/media/{media_id}")
def update_media(
    media_id: int,
    title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    category_id: Optional[int] = Form(None),
    is_favorite: Optional[bool] = Form(None),
    sort_order: Optional[int] = Form(None),
    db: Session = Depends(get_db),
    _: bool = Depends(require_auth),
):
    item = db.query(MediaItem).filter(MediaItem.id == media_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Media not found")

    if title is not None:
        item.title = title
    if description is not None:
        item.description = description
    if category_id is not None:
        item.category_id = category_id if category_id > 0 else None
    if is_favorite is not None:
        item.is_favorite = is_favorite
    if sort_order is not None:
        item.sort_order = sort_order

    db.commit()
    db.refresh(item)
    return item.to_dict()


@router.delete("/media/batch")
def batch_delete_media(ids: list[int] = Form(...), db: Session = Depends(get_db), _: bool = Depends(require_auth)):
    items = db.query(MediaItem).filter(MediaItem.id.in_(ids)).all()
    for item in items:
        file_path = UPLOAD_DIR / item.file_path.lstrip("/uploads/")
        if file_path.exists():
            file_path.unlink()
        if item.thumbnail_path:
            thumb_path = UPLOAD_DIR / item.thumbnail_path.lstrip("/uploads/")
            if thumb_path.exists():
                thumb_path.unlink()
        db.delete(item)
    db.commit()
    return {"message": f"{len(items)} items deleted"}


@router.delete("/media/{media_id}")
def delete_media(media_id: int, db: Session = Depends(get_db), _: bool = Depends(require_auth)):
    item = db.query(MediaItem).filter(MediaItem.id == media_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Media not found")

    # Delete physical files
    file_path = UPLOAD_DIR / item.file_path.lstrip("/uploads/")
    if file_path.exists():
        file_path.unlink()

    if item.thumbnail_path:
        thumb_path = UPLOAD_DIR / item.thumbnail_path.lstrip("/uploads/")
        if thumb_path.exists():
            thumb_path.unlink()

    db.delete(item)
    db.commit()
    return {"message": "Media deleted"}


@router.post("/media/{media_id}/favorite")
def toggle_favorite(media_id: int, db: Session = Depends(get_db), _: bool = Depends(require_auth)):
    item = db.query(MediaItem).filter(MediaItem.id == media_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Media not found")
    item.is_favorite = not item.is_favorite
    db.commit()
    db.refresh(item)
    return {"is_favorite": item.is_favorite}


# ===== Tag APIs =====

@router.get("/tags")
def list_tags(db: Session = Depends(get_db)):
    tags = db.query(Tag).order_by(Tag.name).all()
    result = []
    for tag in tags:
        d = tag.to_dict()
        d["media_count"] = db.query(func.count(media_tags.c.media_id)).filter(
            media_tags.c.tag_id == tag.id
        ).scalar()
        result.append(d)
    return {"tags": result}


@router.post("/tags")
def create_tag(name: str = Form(...), db: Session = Depends(get_db), _: bool = Depends(require_auth)):
    existing = db.query(Tag).filter(Tag.name == name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Tag already exists")
    tag = Tag(name=name)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag.to_dict()


@router.delete("/tags/{tag_id}")
def delete_tag(tag_id: int, db: Session = Depends(get_db), _: bool = Depends(require_auth)):
    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    db.delete(tag)
    db.commit()
    return {"message": "Tag deleted"}


@router.post("/media/{media_id}/tags")
def set_media_tags(media_id: int, tag_ids: list[int] = Form(...), db: Session = Depends(get_db), _: bool = Depends(require_auth)):
    item = db.query(MediaItem).filter(MediaItem.id == media_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Media not found")
    tags = db.query(Tag).filter(Tag.id.in_(tag_ids)).all()
    item.tags = tags
    db.commit()
    db.refresh(item)
    return item.to_dict()


# ===== Stats API =====

@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    total_images = db.query(func.count(MediaItem.id)).filter(
        MediaItem.media_type == "image"
    ).scalar()
    total_videos = db.query(func.count(MediaItem.id)).filter(
        MediaItem.media_type == "video"
    ).scalar()
    total_categories = db.query(func.count(Category.id)).scalar()
    total_size = db.query(func.sum(MediaItem.file_size)).scalar() or 0

    return {
        "total_images": total_images,
        "total_videos": total_videos,
        "total_media": total_images + total_videos,
        "total_categories": total_categories,
        "total_size": total_size,
        "total_size_mb": round(total_size / (1024 * 1024), 2),
    }


# ===== Fix EXIF for existing images =====


@router.post("/media/fix-exif")
def fix_exif(db: Session = Depends(get_db), _: bool = Depends(require_auth)):
    """Fix EXIF rotation on all existing images (re-save + regenerate thumbnails)."""
    from PIL import ImageOps
    import io

    items = db.query(MediaItem).filter(MediaItem.media_type == "image").all()
    fixed = 0
    for item in items:
        try:
            # Fix original file
            file_path = UPLOAD_DIR / item.file_path.lstrip("/uploads/")
            if not file_path.exists():
                continue
            img = Image.open(file_path)
            corrected = ImageOps.exif_transpose(img)
            if corrected is None:
                continue
            if corrected.mode in ('RGBA', 'LA', 'P'):
                bg = Image.new('RGB', corrected.size, (255, 255, 255))
                if corrected.mode == 'P':
                    corrected = corrected.convert('RGBA')
                bg.paste(corrected, mask=corrected.split()[-1] if corrected.mode == 'RGBA' else None)
                corrected = bg
            corrected.save(file_path, "JPEG", quality=95)

            # Regenerate thumbnail
            thumb_path = UPLOAD_DIR / item.thumbnail_path.lstrip("/uploads/")
            if thumb_path.parent.exists():
                create_thumbnail(file_path, thumb_path)

            fixed += 1
        except Exception as e:
            print(f"Fix EXIF failed for {item.id}: {e}")

    return {"message": f"Fixed {fixed} images"}
