# Renta-Ruedas

Aplicación responsive para alquilar vehículos. Incluye una interfaz React/Vite, una API Flask y persistencia SQLite.

## Funcionalidades

- Catálogo de vehículos con imágenes, combustible y tipo de transmisión.
- Registro e inicio de sesión con roles de cliente y administrador.
- Reservas con validación de disponibilidad y consulta de reservas propias.
- Recomendaciones por cantidad de pasajeros, uso y presupuesto.
- Contratos, aceptación al retirar el vehículo y pagos con Mercado Pago Checkout Pro.
- Perfil del cliente con carga privada de licencia de conducir en PDF, JPG o PNG (máximo 5 MB).
- Administración de vehículos, reservas, contratos, pagos y devoluciones.
- Diseño adaptado a celulares, tablets y computadoras.

Los 33 vehículos iniciales y sus tarifas son datos de demostración. Las 30 fotografías están en `frontend/public/images/vehiculos/`. El logo de Renta-Ruedas está en `frontend/public/images/brand/rentaruedas-logo.png`.

## Estructura

```text
rentaruedas/
|-- backend/       API Flask, modelos, servicios y pruebas
|-- frontend/      Aplicación React/Vite y recursos visuales
|-- .gitignore
`-- README.md
```

El entorno virtual, la base SQLite, los documentos cargados y la configuración local se guardan dentro de `backend/`.

## Requisitos

- Python 3.10 o posterior.
- Node.js 22.12 o posterior y npm.

## Instalación

Desde PowerShell, en la carpeta raíz del proyecto:

```powershell
py -m venv backend\.venv
.\backend\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
```

Editá `backend\.env` y reemplazá `RENTARUEDAS_SECRET_KEY` por una clave aleatoria. Mercado Pago es opcional: para habilitar el checkout, agregá el token de prueba de tu cuenta en `MERCADOPAGO_ACCESS_TOKEN`. No compartas ni subas el archivo `.env` o el token.

Instalá las dependencias del frontend:

```powershell
Set-Location frontend
npm ci
```

La base de datos se crea y migra automáticamente al iniciar el backend en `backend\instance\rentaruedas.sqlite3`.

## Ejecución

En una terminal, iniciá la API:

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
python run.py
```

En otra terminal, iniciá el frontend:

```powershell
Set-Location frontend
npm run dev
```

Vite muestra la dirección local, normalmente `http://localhost:5173`. La API está disponible en `http://127.0.0.1:5000`; podés comprobarla en `http://127.0.0.1:5000/api/health`.

## Usuarios de prueba

La base de datos local de esta copia contiene estas cuentas:

| Rol | Correo | Contraseña |
|---|---|---|
| Administrador | `admin@rentaruedas.com` | `admin123` |
| Cliente | `user@user.com` | `user123456` |

Son credenciales locales de demostración; no las uses en producción. La base local no se sube al repositorio. En una instalación nueva, registrá un cliente desde la pantalla de acceso y creá un administrador desde `backend/`:

```powershell
flask --app run:create_app create-admin
```

El comando solicita nombre, correo y contraseña sin mostrar la contraseña en pantalla.

## Pruebas

Backend, desde `backend/`:

```powershell
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
```

Frontend, desde `frontend/`:

```powershell
npm test
npm run lint
npm run build
```
