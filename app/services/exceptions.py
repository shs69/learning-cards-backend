class CardError(Exception):
    pass


class AuthError(Exception):
    pass


class InvalidCredentialsError(AuthError):
    pass


class UserNotFoundError(AuthError):
    pass


class UserAlreadyExistsError(AuthError):
    pass


class TokenNotFoundError(AuthError):
    pass


class TokenExpiredError(AuthError):
    pass


class TokenRevokedError(AuthError):
    pass


class CardNotFound(CardError):
    pass


class PermissionDenied(Exception):
    pass
