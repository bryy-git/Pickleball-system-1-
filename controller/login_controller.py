from model.user_model import UserModel


class LoginController:
    def authenticate(self, username, password):
        if not username or not password:
            return {"success": False, "message": "Fill all fields"}

        user = UserModel.login(username, password)

        if user:
            return {"success": True, "user": user}
        else:
            return {"success": False, "message": "Invalid login"}