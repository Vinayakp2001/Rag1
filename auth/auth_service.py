from fastapi import HTTPException
from jose import JWTError, jwt

# In production, load from environment variables
JWT_SECRET = "enterprise-rag-secret-key"
JWT_ALGORITHM = "HS256"


class AuthService:
    def __init__(self, secret: str = JWT_SECRET, algorithm: str = JWT_ALGORITHM):
        self._secret = secret
        self._algorithm = algorithm

    def decode(self, token: str) -> dict:
        try:
            payload = jwt.decode(token, self._secret, algorithms=[self._algorithm])
            user_id = payload.get("sub")
            roles = payload.get("roles", [])
            if not user_id:
                raise HTTPException(status_code=401, detail="Invalid token: missing subject")
            return {"user_id": user_id, "roles": roles}
        except JWTError:
            raise HTTPException(status_code=401, detail="Invalid or expired token")

    def require_role(self, token: str, required_role: str) -> dict:
        identity = self.decode(token)
        if required_role not in identity["roles"]:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return identity
