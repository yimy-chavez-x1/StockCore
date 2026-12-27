# StockCore

Punto de venta y gestión de inventario. Al registrar una venta, el stock se descuenta automáticamente.

**Demo:** https://stockcore-ventas.onrender.com

Usuario `demo`, contraseña `stockcore-demo` (rol trabajador). Si nadie ha entrado hace un rato, la primera carga puede tardar cerca de un minuto.

**Stack:** Django + Django REST Framework, PostgreSQL, JWT y React.

## Funciones

- Venta con buscador (compatible con lector de códigos) y descuento automático de stock.
- Inventario: productos, categorías, ajustes de stock y aviso de stock bajo.
- Anulación de ventas, que devuelve el stock y deja registrado quién la hizo.
- Historial de ventas y dashboard con los totales del día y del mes.
- Usuarios con dos roles: administrador y trabajador.

## Levantar el backend

Requisitos: Python 3.12 o superior y PostgreSQL. Los comandos son para PowerShell.

1. Crear la base de datos `stockcore` en PostgreSQL.
2. Copiar `.env.example` como `.env` en la raíz y completar los valores.
3. Instalar y migrar:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

El usuario creado con `createsuperuser` tiene rol `admin`. El panel de Django queda en `http://localhost:8000/admin/`.

## Levantar el frontend

Requisito: Node 22.12 o superior. En otra terminal, con el backend corriendo:

```powershell
cd frontend
npm install
npm run dev
```

La aplicación queda en `http://localhost:5173`. Vite reenvía `/api` a Django, por eso no hace falta configurar CORS en desarrollo.

## Publicar en Render

`render.yaml` define los dos servicios: Django (`stockcore-ventas-api`) y React (`stockcore-ventas`). La base de datos va en Neon.

1. En Render: **New → Blueprint** y elegir este repositorio.
2. Completar `DATABASE_URL` (la dirección que entrega Neon), `ADMIN_USERNAME` y `ADMIN_PASSWORD`.

Al publicar se crean las tablas, el administrador y un usuario `demo` con rol `trabajador`. Los productos de prueba recuperan su stock cada vez que el servicio despierta.

## Tests

Desde `backend/`:

```powershell
python manage.py test
```

## API de autenticación

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| POST | `/api/auth/register/` | Admin | Crea un usuario con rol `trabajador` |
| POST | `/api/auth/login/` | Público | Devuelve `access`, `refresh` y el usuario con su rol |
| POST | `/api/auth/refresh/` | Público | Cambia un `refresh` por un `access` nuevo |
| GET | `/api/auth/me/` | Con token | Datos del usuario actual |

Las rutas protegidas esperan la cabecera `Authorization: Bearer <access>`. El token `access` dura 30 minutos y el `refresh`, un día.

## API de productos, ventas y usuarios

Todas exigen token.

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| GET | `/api/productos/`, `/api/categorias/` | Todos | Lista el inventario |
| POST, PATCH, DELETE | `/api/productos/`, `/api/categorias/` | Admin | Crea, edita o elimina (los dos últimos con `<id>/`) |
| POST | `/api/productos/<id>/ajustar-stock/` | Admin | Suma o resta: `{"cantidad": -3}` |
| POST | `/api/ventas/` | Todos | Vende: `{"items": [{"producto": 1, "cantidad": 2}]}` |
| GET | `/api/ventas/` | Todos | Historial paginado; el trabajador ve solo sus ventas |
| POST | `/api/ventas/<id>/anular/` | Admin | Anula la venta y devuelve el stock |
| GET | `/api/dashboard/` | Admin | Totales, más vendidos y stock bajo |
| GET, PATCH | `/api/usuarios/` | Admin | Lista usuarios y cambia su rol o estado (PATCH con `<id>/`) |

## Decisiones de diseño

- **Una venta se guarda completa o no se guarda.** Usa una transacción y bloquea los productos (`select_for_update`), así dos personas no pueden vender la misma última unidad.
- **El precio lo pone el servidor** y se copia en cada venta, para que un cambio de precio no altere el historial.
- **El stock no se edita junto al producto.** Se ajusta sumando o restando, para no pisar ventas hechas mientras el formulario estaba abierto.
- **Las ventas se anulan, no se borran.** Quedan en el historial, pero no suman en el dashboard. Al anular se bloquea la venta, así el stock no se devuelve dos veces.
- **Los usuarios se desactivan, no se borran,** para conservar sus ventas.

## Roles

- **admin:** gestiona productos y usuarios, ve todas las ventas y las puede anular.
- **trabajador:** vende, consulta el inventario y ve sus propias ventas.

Solo un administrador puede crear cuentas. Las nuevas parten como `trabajador` y el rol se cambia después en Usuarios.
