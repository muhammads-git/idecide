from pwdlib import PasswordHash
from fastapi import Request, Response, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime, timezone
import secrets
import hashlib

from app.database import get_db
from app.models import RefreshToken, User
from app.auths.jwt import decodeAccessToken, createAccessToken


class PasswordManger:
    def __init__(self):
        self.password_hash = PasswordHash.recommended()

    def hashPassword(self, plain_password: str):
        return self.password_hash.hash(plain_password)

    def verifyPassword(self, plain_password, hashed_password):
        return self.password_hash.verify(plain_password, hashed_password)


# Get cookies from browser
def getCookie(request: Request, cookie_name: str):
    return request.cookies.get(cookie_name)


# Refresh token rotation and validation
async def refreshTokenRotation(
    request: Request,
    db: AsyncSession
):
   
    # 1. Get refresh token from browser
    refresh_token = getCookie(request, cookie_name="refresh_token")

    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired. Please login again."
        )

    # 2. Hash the raw refresh token
    hashed_ref_token = hashRefreshToken(refresh_token)
    print(f'Hashed Refresh Token...{hashed_ref_token}')

    # 3. Find matching token in database
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.refresh_token == hashed_ref_token
        )
    )

    db_refresh_token = result.scalar_one_or_none()
    print(f"Db's hashed ref token :{db_refresh_token.refresh_token}")

    if not db_refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token."
        )

    # 4. Check expiration
    if datetime.now(timezone.utc) >= db_refresh_token.expire_at:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired. Please login again."
        )

    # 5. Check whether token was already revoked
    if db_refresh_token.is_revoked:
        try:
            await db.execute(
                update(RefreshToken)
                .where(
                    RefreshToken.family_id == db_refresh_token.family_id
                )
                .values(is_revoked=True)
            )

            await db.commit()

        except Exception:
            await db.rollback()
            raise

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token reuse detected. Please login again."
        )

    try:
        # 6. Fetch user
        result = await db.execute(
            select(User).where(
                User.id == db_refresh_token.user_id
            )
        )

        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User no longer exists."
            )

        # 7. Generate new tokens
        access_token = createAccessToken({
            "sub": user.username,
            "user_id": user.id
        })

        if not access_token:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to generate access token."
            )

        refresh_token = generateRefreshToken()

        print('Revoking Old token......')
        # 8. Revoke old refresh token
        db_refresh_token.is_revoked = True

        # 9. Store new refresh token hash
        new_db_token = RefreshToken(
            user_id=user.id,
            family_id=db_refresh_token.family_id,
            refresh_token=hashRefreshToken(refresh_token)
        )

        db.add(new_db_token)

        # 10. Commit database changes
        await db.commit()
        
        ## save cookies in request.state firsttt
        request.state.new_access_token = access_token
        request.state.new_refresh_token = refresh_token

        # 12. Return authenticated user payload
        return {
            "sub": user.username,
            "user_id": user.id
        }

    except Exception:
        await db.rollback()
        raise


# Authenticate the user
async def getCurrentUser(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db)
):
    
    print(f'Accesing cookie.....')
    # 1. Get access token
    access_cookie = getCookie(
        request,
        cookie_name="access_token"
    )

    # 2. Decode access token if available
    payload = decodeAccessToken(access_cookie) if access_cookie else None

    # 3. If missing or invalid, attempt refresh rotation
    if payload is None:
        payload = await refreshTokenRotation(
            request=request,
            db=db
        )

    # 4. Return authenticated user payload
    return payload


# Generate refresh token
def generateRefreshToken():
    return secrets.token_urlsafe(32)


# Hash refresh token before storing in database
def hashRefreshToken(raw_token: str):
    return hashlib.sha256(raw_token.encode()).hexdigest()
