from rest_framework_simplejwt.tokens import RefreshToken

def get_tokens_for_user(user, organization):
    token = RefreshToken.for_user(user)
    token["organization"] = organization
    token["role"] = user.role
    return token
