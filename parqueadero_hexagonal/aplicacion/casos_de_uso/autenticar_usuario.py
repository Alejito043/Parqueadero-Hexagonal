# =============================================================
# APLICACIÓN / CASO DE USO: Autenticar Usuario
# Lógica de autenticación y registro de usuarios.
# =============================================================

import hashlib
from dominio.puertos.repositorios import IUsuarioRepositorio


class AutenticarUsuarioUseCase:
    """Caso de uso: autenticar un usuario con usuario y contraseña."""

    def __init__(self, usuario_repo: IUsuarioRepositorio):
        self._repo = usuario_repo

    def ejecutar(self, usuario: str, contrasena: str):
        """
        Retorna el objeto Usuario si las credenciales son válidas, o None.
        Lanza ValueError si el usuario está desactivado.
        """
        usuario_obj = self._repo.obtener_por_usuario(usuario)
        if not usuario_obj:
            return None
        if not usuario_obj.activo:
            raise ValueError("Este usuario ha sido desactivado.")
        password_hash = hashlib.sha256(contrasena.encode()).hexdigest()
        if usuario_obj.password_hash == password_hash:
            return usuario_obj
        return None


class RegistrarUsuarioUseCase:
    """Caso de uso: registrar un nuevo usuario en el sistema."""

    def __init__(self, usuario_repo: IUsuarioRepositorio):
        self._repo = usuario_repo

    def ejecutar(self, usuario: str, email: str, contrasena: str,
                 contrasena_confirm: str, rol: str = "operador") -> int:
        """
        Valida y crea un nuevo usuario. Retorna el ID del nuevo usuario.
        """
        # Validar coincidencia de contraseñas
        if contrasena != contrasena_confirm:
            raise ValueError("Las contraseñas no coinciden.")

        # Validaciones de formato
        if not usuario or len(usuario) < 3:
            raise ValueError("El usuario debe tener al menos 3 caracteres.")
        if not email or "@" not in email or "." not in email:
            raise ValueError("Email no válido.")
        if not contrasena or len(contrasena) < 6:
            raise ValueError("La contraseña debe tener al menos 6 caracteres.")

        # Verificar unicidad
        if self._repo.existe_usuario(usuario):
            raise ValueError(f"El usuario '{usuario}' ya existe.")
        if self._repo.existe_email(email):
            raise ValueError(f"El email '{email}' ya está registrado.")

        # Hashear y guardar
        password_hash = hashlib.sha256(contrasena.encode()).hexdigest()
        return self._repo.crear(usuario, email, password_hash, rol)
