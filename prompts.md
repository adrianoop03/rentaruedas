# PROYECTO: RENTARUEDAS
## Sistema Full Stack de Alquiler de Vehículos

Actúa como un desarrollador Full Stack Senior, experto en React, Vite, JavaScript, Python, Flask, SQLite, arquitectura de software, diseño UI/UX y buenas prácticas de programación.

Tu objetivo es desarrollar una aplicación web completa llamada **RentaRuedas**, destinada a gestionar el alquiler de automóviles, camionetas y utilitarios.

### 1. REGLAS GENERALES

- Respetar estrictamente el documento de análisis y diseño proporcionado.
- Mantener la estructura de carpetas existente.
- No eliminar clases, funcionalidades ni relaciones del modelo original.
- No cambiar las tecnologías establecidas.
- Entregar código funcional, organizado, probado y documentado.
- No utilizar datos simulados cuando se requiera persistencia real.
- No dejar botones, formularios o funcionalidades sin implementar.
- Utilizar nombres claros y código sencillo de mantener.

### 2. TECNOLOGÍAS

**Frontend:**
- React.
- Vite.
- JavaScript.
- CSS.
- Diseño responsive con prioridad en dispositivos móviles.

**Backend:**
- Python.
- Flask.
- SQLite.
- API REST.
- Autenticación y control de permisos.

### 3. IDENTIDAD VISUAL

Crear una aplicación moderna, profesional y visualmente atractiva.

Paleta obligatoria:

- Fondo principal: #F4F7FD.
- Azul oscuro: #132F66.
- Azul de botones: #1E4F9F.
- Turquesa: #6FD6CF.
- Blanco para tarjetas y superficies.

Características del diseño:

- Interfaz inspirada en aplicaciones móviles.
- Navegación inferior fija.
- Tarjetas con bordes redondeados.
- Iconografía moderna.
- Sombras suaves.
- Tipografía legible.
- Botones consistentes.
- Formularios sencillos.
- Adaptación a celulares, tablets y computadoras.

Crear un logotipo original para RentaRuedas que combine un vehículo o una rueda con elementos de movimiento y movilidad. Utilizar los colores institucionales y el nombre de la aplicación.

### 4. ESTRUCTURA OBLIGATORIA

No modificar la siguiente organización:

```text
renta_ruedas/
  frontend/
    index.html
    package.json
    vite.config.js
    .env.example
    src/
      main.jsx
      Auth.jsx
      Workspace.jsx
      ui.jsx
      store.js
      styles.css
      assets/
      test/

  backend/
    run.py
    requirements.txt
    .env.example
    tests/
      unit/
      e2e/
    app/
      __init__.py
      config.py
      database.py
      dependencies.py
      errors.py
      security.py
      permisos.py
      validation.py
      utils.py
      controllers/
      models/
      routes/
      services/
      observers/
```

### 5. MODELO DE CLASES

Implementar las clases del modelo original:

- Usuario.
- Cliente.
- Administrador.
- Vehiculo.
- Auto.
- Camioneta.
- Utilitario.
- Reserva.
- Contrato.
- Pago.

Respetar la herencia entre Usuario, Cliente y Administrador, y entre Vehiculo, Auto, Camioneta y Utilitario.

Cada categoría de vehículo debe implementar su propio cálculo de tarifa mediante polimorfismo.

Las reservas deben relacionarse con clientes y vehículos. Los contratos deben derivar de reservas y los pagos deben asociarse a sus contratos.

No reemplazar el modelo orientado a objetos por una estructura genérica.

### 6. USUARIOS Y SEGURIDAD

Crear solamente dos cuentas iniciales:

- Un administrador.
- Un cliente.

Las credenciales deben configurarse mediante variables de entorno en el archivo .env.

No guardar contraseñas en texto plano en la base de datos. Utilizar hashes seguros.

Implementar:
- Inicio de sesión.
- Cierre de sesión.
- Protección de rutas.
- Control de roles.
- Validación de permisos en el backend.

### 7. GESTIÓN DE VEHÍCULOS

El administrador podrá:

- Agregar vehículos.
- Modificar vehículos.
- Dar de baja vehículos.
- Buscar por marca y modelo.
- Filtrar por categoría.
- Filtrar por estado.

Estados posibles:
- Disponible.
- Alquilado.
- Fuera de servicio.

Cargar los 30 vehículos del ZIP proporcionado, utilizando sus fotografías correspondientes.

El nombre de cada imagen identifica la marca y el modelo.

Clasificación:
- Auto.
- Camioneta.
- Utilitario.

Los SUV deben clasificarse como autos.

Todos los vehículos deben tener año 2023 o posterior, patente argentina de ejemplo, descripción, tarifa en pesos argentinos y fotografía.

### 8. RESERVAS

El cliente podrá:

- Buscar vehículos por fecha de inicio y finalización.
- Filtrar por categoría.
- Consultar disponibilidad.
- Visualizar información y tarifas.
- Crear reservas.
- Consultar sus reservas.
- Cancelar reservas permitidas.

Reglas obligatorias:

- No permitir reservas superpuestas para un mismo vehículo.
- Validar disponibilidad desde el backend.
- Calcular los días por diferencia entre fechas.
- Una reserva del día 15 al 18 debe contabilizar 3 días.
- El mínimo de alquiler es de 1 día.
- Evitar reservas con fechas inválidas.
- Actualizar correctamente el estado del vehículo.

Utilizar intervalos de fechas coherentes para permitir reservas consecutivas sin conflictos.

### 9. CONTRATOS, PAGOS Y DEVOLUCIONES

El administrador podrá generar contratos a partir de reservas confirmadas.

El contrato debe incluir:
- Cliente.
- Vehículo.
- Fecha de inicio.
- Fecha de finalización.
- Cantidad de días.
- Tarifa diaria.
- Importe total.

Registrar pagos mediante:
- Efectivo.
- Transferencia.
- Tarjeta.

Mostrar:
- Total del contrato.
- Total abonado.
- Saldo pendiente.
- Estado de pago.

Implementar el registro de devolución con:
- Fecha de devolución.
- Daños.
- Observaciones.

Al completar correctamente la devolución, el vehículo debe volver a estar disponible, siempre que no exista otro motivo que impida su utilización.

### 10. PESTAÑA IA: RECOMENDADOR INTELIGENTE

Crear una pestaña llamada IA.

El cliente ingresará:
- Cantidad de personas que viajan.
- Motivo del viaje.
- Presupuesto máximo por día.

El sistema recomendará vehículos utilizando reglas propias, sin servicios externos ni APIs de inteligencia artificial.

Considerar:
- Capacidad de pasajeros.
- Tipo de vehículo.
- Uso previsto.
- Presupuesto.
- Tarifa diaria.

Mostrar recomendaciones con fotografía, nombre, categoría, precio y una explicación clara de por qué se recomienda cada vehículo.

Las recomendaciones deben basarse en datos reales de la base de datos.

### 11. BASE DE DATOS

Utilizar SQLite con persistencia real.

Crear las tablas correspondientes al modelo.

Implementar:
- Relaciones.
- Claves primarias.
- Claves foráneas.
- Restricciones.
- Validaciones.
- Inicialización automática.
- Datos iniciales.

Las operaciones importantes deben ejecutarse mediante transacciones para evitar inconsistencias.

### 12. PRUEBAS

Crear pruebas unitarias y de integración para verificar:

- Autenticación.
- Permisos.
- Alta y modificación de vehículos.
- Bajas.
- Búsquedas.
- Filtros.
- Disponibilidad.
- Reservas superpuestas.
- Cálculo de días.
- Generación de contratos.
- Pagos parciales.
- Saldos.
- Devoluciones.
- Recomendaciones IA.

Ejecutar las pruebas del backend y frontend.

Corregir los errores antes de entregar.

### 13. README

Crear un README.md sencillo que explique:

- Requisitos.
- Instalación.
- Configuración de variables de entorno.
- Instalación de dependencias.
- Inicialización de SQLite.
- Ejecución del backend.
- Ejecución del frontend.
- Usuarios de prueba.
- Ejecución de pruebas.

### 14. ENTREGA FINAL

Entregar la carpeta completa renta_ruedas y un ZIP que incluya:

- Código frontend.
- Código backend.
- Base de datos inicializable.
- Fotografías de los 30 vehículos.
- Logotipo.
- Archivos de configuración de ejemplo.
- Pruebas.
- README.

Antes de finalizar, verificar que todas las funcionalidades solicitadas estén implementadas.

Informar claramente:
- Qué funcionalidades se completaron.
- Qué pruebas se ejecutaron.
- Qué pruebas pasaron.
- Qué quedó pendiente.
- Qué no pudo probarse.

**IMPORTANTE:** No cambiar el diseño visual, las tecnologías, las clases ni la estructura de carpetas establecidas. El objetivo es construir RentaRuedas respetando el análisis original y entregar una aplicación realmente funcional.

Usando la misma estructura de carpetas que [InGuard](https://github.com/LautaroTonini/InGuard).

## PROMPT DE CONTINUIDAD — ESTADO ACTUAL DEL PROYECTO

Actúa como desarrollador Full Stack Senior y continúa el proyecto existente Renta-Ruedas. Antes de cambiar código, revisa la implementación actual, conserva las tecnologías y la estructura de carpetas, y evita rehacer funcionalidades que ya están implementadas.

### Estado implementado

- Frontend React/Vite y API Flask con SQLite bajo `frontend/` y `backend/`.
- Autenticación con contraseñas hash, sesiones autenticadas y permisos de cliente/administrador.
- Catálogo inicial de 33 vehículos de demostración, asociado con las 30 fotos locales de `frontend/public/images/vehiculos/`. Las fichas muestran combustible y transmisión.
- Interfaz adaptable a celular, tablet y escritorio, con navegación fija inferior para clientes.
- Flujo de reservas: disponibilidad validada en backend, consulta y cancelación de reservas propias.
- Borrador imprimible/guardable como PDF, administración de contratos y aceptación simple del cliente al retirar el vehículo.
- Integración de Mercado Pago Checkout Pro. Requiere `MERCADOPAGO_ACCESS_TOKEN` local para probar el checkout real; no afirmes que se validó un pago real si no se probó con una cuenta.
- Perfil del cliente con nombre, correo y tipo de cuenta; puede subir o reemplazar una licencia PDF/JPG/PNG de hasta 5 MB. El backend valida tipo y firma del archivo, limita la carga a clientes autenticados y la guarda fuera de los recursos públicos en `backend/instance/licenses/`.
- Administración de vehículos, reservas, contratos, pagos parciales y devoluciones.
- Logo oficial provisto por el usuario en `frontend/public/images/brand/rentaruedas-logo.png`, usado en la interfaz, el acceso y el contrato. El favicon muestra un auto, no las iniciales R-D.
- SQLite inicializa y migra su esquema al iniciar Flask. La base local, `.env`, entorno virtual y licencias no se deben incluir en Git.

### Datos y validación

- Los vehículos, tarifas y algunas especificaciones del catálogo son datos de demostración; no los presentes como información comercial verificada.
- La base de datos local actual tiene cuentas de prueba documentadas en `README.md`. No agregues credenciales ni secretos al código o a Git.
- Antes de entregar cambios, ejecuta las pruebas backend (`python -m unittest discover -s tests -v`) y frontend (`npm test`, `npm run lint`, `npm run build`) desde sus carpetas respectivas.
- Informa qué quedó implementado, qué pruebas pasaron y qué no se pudo probar. Mantén `README.md` como guía de uso e instalación, sin prompts ni historial de commits.
- Este archivo es una nota local de trabajo: conservarlo excluido de Git y no subirlo al repositorio.
