# =========================
# AUTH HELPER FUNCTIONS
# =========================

def get_user(request):
    """
    Returns currently logged-in username from cookies
    """
    return request.cookies.get("user")


def get_role(request):
    """
    Returns role of current user (admin / student)
    """
    return request.cookies.get("role")


def is_logged_in(request):
    """
    Check if user is logged in
    """
    return request.cookies.get("user") is not None


def is_admin(request):
    """
    Check if current user is admin
    """
    return request.cookies.get("role") == "admin"


def is_student(request):
    """
    Check if current user is student
    """
    return request.cookies.get("role") == "student"