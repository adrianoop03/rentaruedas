# Renta-Ruedas

Prompts de trabajo para desarrollar y presentar Renta-Ruedas, el sistema de alquiler de vehiculos del final de Programacion 2. El proyecto de modelado contempla administracion de flota, reservas, contratos, pagos, devoluciones y recomendaciones de vehiculos.

> Estos prompts guian a un asistente de codigo; no son controles de seguridad ejecutables por si solos. La proteccion real de ramas, las revisiones obligatorias y los checks deben configurarse en GitHub. Ningun prompt reemplaza la revision y aprobacion del equipo.

## Arquitectura objetivo

- **Frontend:** React con Vite. Interfaz para clientes y administradores.
- **Backend:** API REST con Flask. Validacion, reglas de negocio y acceso a datos se mantienen fuera de los componentes React.
- **Persistencia:** SQLite para el alcance del final.
- **Recomendador local:** aplica reglas claras sobre el catalogo guardado en SQLite y funciona sin internet, claves ni servicios externos. Recomienda autos, camionetas y utilitarios comercializados en Argentina, con ano modelo 2024 o posterior, teniendo en cuenta pasajeros, uso y presupuesto. Marcas de ejemplo: Fiat (Cronos), Toyota, Peugeot, Chevrolet, Ford y Nissan. No es un modelo generativo: se debe presentar como motor local de recomendaciones, explicar sus criterios y no afirmar que usa un LLM.
- **Repositorio:** `main` para versiones aprobadas, `develop` para integracion y pruebas, y las ramas de trabajo acordadas `feature/backend` y `feature/frontend`.

El recomendador local no requiere internet ni una clave. El catalogo debe distinguir marca, modelo, ano modelo, categoria, capacidad, uso recomendado, precio y disponibilidad. Usar informacion de vehiculos y precios que el equipo haya verificado; si se cargan datos ficticios para la demostracion, identificarlos claramente como datos de ejemplo. Los ejemplos de marcas no implican que se haya verificado o cargado un catalogo completo.

## Estructura y estado actual

El frontend y el backend son carpetas hermanas en la raiz del proyecto:

```text
Renta-Ruedas/
|-- frontend/   React + Vite
|-- backend/    Flask + SQLite
|-- README.md
`-- .gitignore
```

La aplicacion permite registrarse como cliente, iniciar sesion, recibir recomendaciones, crear y cancelar reservas, y administrar flota, reservas, contratos, pagos parciales y devoluciones. Los administradores se crean desde la consola del backend; el registro publico nunca permite elegir el rol.

La estructura sigue una separacion modular inspirada en InGuard, adaptada a Renta-Ruedas:

```text
backend/
|-- app/
|   |-- config.py
|   |-- controllers/  # HTTP, validacion de entrada y respuestas
|   |-- models/       # Entidades y consultas SQLite
|   |-- routes/       # Blueprints por recurso
|   |-- services/     # Reglas de negocio
|   |-- database.py   # Conexion, esquema, migraciones y datos demo
|   |-- security.py   # Autenticacion y permisos por rol
|   `-- __init__.py   # Application factory y comando create-admin
|-- tests/
|   |-- e2e/          # API completa con SQLite temporal
|   `-- unit/         # Reglas de fechas y reservas
|-- requirements.txt
`-- run.py

frontend/
`-- src/
    |-- components/   # Componentes reutilizables
    |-- pages/        # Vistas de cliente y administracion
    |-- services/     # API, sesion, fechas y formato
    `-- test/         # Pruebas de formato y hora local
```

Los controladores reciben las solicitudes HTTP y delegan la logica en servicios; los modelos encapsulan las consultas al almacenamiento. React consume la API Flask mediante el proxy de Vite durante el desarrollo.

El backend precarga 31 autos, camionetas y utilitarios modelo 2024 o posterior de marcas comercializadas en Argentina: Fiat Cronos, Fiorino, Pulse, Fastback y Strada; Toyota Yaris, Corolla, Corolla Cross y Hilux; Peugeot 208, 2008 y Partner; Chevrolet Tracker, Onix, Montana y S10; Ford Ranger, Territory y Maverick; Nissan Frontier, Kicks y Versa; Volkswagen Polo, Virtus y Taos; Renault Duster, Oroch y Kangoo; Citroen C3 y Berlingo; y Jeep Renegade. Los precios diarios son ficticios para probar filtros; cada registro lleva `is_demo: true` y no representa una tarifa oficial ni disponibilidad comercial real. La carga agrega modelos demo faltantes sin duplicar registros ni borrar vehiculos existentes. Los vehiculos agregados desde el panel tambien se identifican como datos demo.

Las fotografias del catalogo son ilustrativas y pueden mostrar una version o mercado distinto del registro de demostracion. Se guardan localmente en `frontend/public/images/vehicles/`; la aplicacion no necesita conectarse a un servicio de imagenes para mostrarlas.

| Vehiculo | Credito | Licencia y fuente |
|---|---|---|
| Fiat Cronos | Arthur RPereira | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) · [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Fiat_Cronos_2025_front_end_with_headlights_off.jpg) |
| Toyota Yaris | Alexander-93 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:2024_Toyota_Yaris_Hybrid_130_%28XP210%29_IMG_9425.jpg) |
| Peugeot 208 | Alexander-93 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Peugeot_208_B_facelift_Automesse_Ludwigsburg_2024_IMG_1534.jpg) |
| Chevrolet Tracker | Just a Man | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:2024_Chevrolet_Tracker_1.2_Turbo_AT.jpg) |
| Ford Ranger | Just a Man | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:2024_Ford_Ranger_V6_Limited_%28Argentina%29,_front_side.jpg) |
| Nissan Frontier | Bull-Doser | Dominio publico · [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:2024_Nissan_Frontier_au_SIAM_2024.jpg) |
| Fiat Fiorino | Maxi-Napo-99 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:2023_Fiat_Fiorino_Endurance_1.4_Fire_Evo_%28facelift%29.jpg) |

En PowerShell, desde la carpeta raiz del proyecto, configura el entorno y las variables locales:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
Copy-Item backend\.env.example .env
```

Antes de ejecutar, reemplaza `RENTARUEDAS_SECRET_KEY` en `.env` por una clave aleatoria de desarrollo. No compartas ni subas ese archivo. En una terminal, inicia la API:

```powershell
.\.venv\Scripts\Activate.ps1
Set-Location backend
python run.py
```

En otra terminal, inicia React:

```powershell
Set-Location frontend
npm ci
npm run dev
```

La interfaz queda disponible en la URL que informa Vite (habitualmente `http://localhost:5173`) y la API en `http://127.0.0.1:5000`. Al iniciar el backend se crea `instance\rentaruedas.sqlite3`. La carpeta `instance/` (singular) contiene datos locales generados en ejecucion, como la base SQLite con cuentas y reservas. No contiene codigo fuente; esta excluida de Git y no debe subirse al repositorio. Para dar de alta el primer administrador, desde una terminal con el entorno Python activado:

```powershell
Set-Location backend
flask --app run:create_app create-admin
```

El comando solicita nombre, correo y contrasena sin imprimirla. Para ejecutar las pruebas desde la raiz:

```powershell
.\.venv\Scripts\Activate.ps1
Set-Location backend
python -m unittest discover -s tests -v
```

En otra terminal, valida frontend con `npm test`, `npm run lint` y `npm run build` desde `frontend`.

### Preparar la presentacion en otra computadora

Clona el repositorio y usa la rama aprobada `main`:

```powershell
git clone https://github.com/adrianoop03/rentaruedas.git
Set-Location rentaruedas
git switch main
```

Instala Python 3.10 o posterior, Node.js 22.12 o posterior, Git y npm. Crea un entorno virtual Python, instala `backend\requirements.txt` y ejecuta `npm ci` dentro de `frontend`. Cada computadora crea su propia base en `instance/`; las cuentas y reservas de esta computadora no se copian al clonar.

Para preparar ambos accesos de demostracion en la notebook:

1. Inicia el backend y frontend con los comandos anteriores.
2. En la pantalla de acceso, selecciona **Registrate** y crea la cuenta cliente que usaras en la presentacion.
3. En otra terminal, con el entorno Python activo, ejecuta `flask --app run:create_app create-admin` desde `backend`. Elige y guarda el correo y la contrasena del administrador; el comando los solicita y no los imprime.
4. Cierra la sesion de cliente y entra con las credenciales de administrador para mostrar el panel de administracion.

Los roles se determinan en el backend. El registro publico solo crea clientes; no ingreses credenciales reales de produccion en una instalacion de demostracion.

### Endpoints disponibles

- `GET /api/health`: comprueba que la API responde.
- `POST /api/register`, `POST /api/login`, `GET /api/me`: registro de cliente, inicio de sesion y perfil autenticado.
- `GET /api/vehicles`: catalogo activo. `POST`, `PATCH` y `DELETE /api/vehicles` y `/api/vehicles/<id>` requieren rol administrador.
- `GET /api/admin/vehicles`: inventario de administracion, incluidos vehiculos fuera de servicio.
- `POST /api/recommendations`: recibe `passengers`, `usage` (`ciudad`, `familiar`, `trabajo`, `carga` o `mixto`) y `budget_ars_per_day`; puede recibir tambien `pickup_at` y `return_at`. Filtra disponibilidad, ano modelo 2024 o posterior, capacidad, uso y presupuesto, ordena por tarifa diaria y explica las coincidencias. La respuesta identifica el modo como `local_rules`.
- `GET` y `POST /api/reservations`: consulta reservas propias (o todas, para administracion) y crea reservas autenticadas. `POST /api/reservations/<id>/cancel` permite cancelar una reserva propia hasta 12 horas antes del retiro.
- `GET /api/contracts`: contratos para administracion. `POST /api/reservations/<id>/contract`, `POST /api/contracts/<id>/payments` y `POST /api/contracts/<id>/return` gestionan contratos, pagos parciales y devoluciones (solo administracion).

Las fechas de retiro y devolucion se interpretan como hora local de Argentina. El alquiler se factura por dias calendario inclusivos, con un minimo de un dia. La disponibilidad bloquea el intervalo de alquiler y una hora adicional para la devolucion.

Ejemplo de solicitud:

```json
{
  "passengers": 4,
  "usage": "ciudad",
  "budget_ars_per_day": 80000
}
```

## Reglas para trabajar con el asistente

Copiar este bloque al inicio de cada sesion de trabajo:

```text
Actua como asistente de programacion para un proyecto educativo de Programacion 2.
El equipo es responsable de las decisiones y vos sos una herramienta supervisada.

REGLAS DE APROBACION
1. Antes de editar, inspecciona el estado y los archivos relevantes. Resume el problema,
   el alcance propuesto, los archivos que planeas tocar, los riesgos y las pruebas.
2. No edites ningun archivo hasta que el usuario apruebe expresamente ese plan.
3. La aprobacion cubre solo el alcance y archivos indicados. Si aparece una necesidad
   fuera de ese alcance, detente, explica el motivo y pide aprobacion nueva.
4. No hagas commits, push, merge, cambio de rama, instalacion de dependencias,
   migraciones destructivas ni cambios de configuracion externa sin permiso expreso.
5. No inventes reglas de negocio que no esten en el modelo o en los criterios dados.
   Presenta las dudas como preguntas y espera respuesta.
6. No digas que una prueba paso si no la ejecutaste. Informa comandos y resultados reales.
7. Trabaja en cambios pequenos, legibles y faciles de revisar. No reformatees ni
   reescribas archivos ajenos al alcance.

AL TERMINAR UN CAMBIO APROBADO
- Resume que cambiaste y por que, con rutas de archivos.
- Informa pruebas ejecutadas y su resultado, o por que no se pudieron ejecutar.
- Indica riesgos, supuestos pendientes y el siguiente paso sugerido.
- No crees el commit: propone un mensaje y espera autorizacion.
```

## Flujo de Git y commits

Flujo esperado:

1. Crear cada rama de trabajo desde `develop`: `feature/backend` o `feature/frontend`.
2. Hacer cambios chicos y probarlos en la rama correspondiente.
3. Abrir Pull Request hacia `develop`; revisar diff, criterios y checks.
4. Probar la integracion en `develop`.
5. Abrir un Pull Request de `develop` a `main` cuando el equipo apruebe una version.
6. No trabajar directamente sobre `main`. Usar GitKraken para visualizar ramas, commits, diffs y Pull Requests; confirmar cada operacion antes de ejecutarla.

`feature/backend` y `feature/frontend` pueden ser las ramas acordadas para este trabajo. Para equipos o tareas mas grandes, conviene crear ramas por tarea (por ejemplo, `feature/backend-vehiculos`) para evitar que dos personas compartan una rama y se bloqueen.

Usar commits pequenos, cada uno con un cambio coherente:

| Tipo | Uso | Ejemplo |
|---|---|---|
| `feat` | Funcion nueva: endpoint, pantalla o componente | `feat(backend): agregar consulta de vehiculos` |
| `fix` | Correccion de un error | `fix(backend): rechazar reservas con fechas invertidas` |
| `docs` | Documentacion y docstrings | `docs: documentar ejecucion local` |
| `test` | Pruebas nuevas o cambios solo de pruebas | `test(backend): cubrir fechas limite de reserva` |
| `refactor` | Reorganizacion sin cambiar comportamiento | `refactor(backend): separar logica de reservas` |
| `chore` | Herramientas, configuracion o dependencias | `chore: agregar plantilla de variables de entorno` |
| `style` | Formato sin cambio de logica | `style(frontend): ordenar formato de componentes` |

Formato sugerido: `tipo(ambito): verbo breve en infinitivo`. No mezclar una funcionalidad, un arreglo y una reformulacion grande en el mismo commit. El asistente puede **proponer** el mensaje; una persona revisa el diff y ejecuta el commit.

El mensaje debe explicar el cambio concreto: por ejemplo, `fix(backend): rechazar retiros en fechas pasadas`. Evita mensajes genericos como `fix solucion de codigo`.

## Prompts para desarrollar la app

Usar el bloque de reglas anterior en cada etapa. Ejecutar los prompts en orden. Cada etapa comienza con inspeccion y propuesta; no se autoriza a si misma a editar.

### 1. Analizar el repositorio y planificar

```text
Analiza el repositorio actual de Renta-Ruedas sin editar archivos ni ejecutar operaciones
de Git que cambien el estado. El frontend React/Vite puede estar incompleto y el backend
Flask puede no existir todavia: verifica el estado real antes de asumirlo.

Usa como alcance funcional las historias del proyecto de modelado:
1) Administrador: alta, consulta, modificacion y baja de vehiculos; mostrar si estan
   disponibles, alquilados o fuera de servicio.
2) Cliente: buscar por fechas y tipo, ver disponibilidad, reservar, consultar y cancelar
   sus reservas.
3) Administrador: generar contrato desde una reserva, registrar pagos y procesar la
   devolucion con fecha y estado recibido.
4) Cliente: recibir recomendaciones segun cantidad de pasajeros, uso y presupuesto.

La arquitectura objetivo es React + Flask como API REST + SQLite. El recomendador es
local, basado en reglas explicables y sin LLM. Debe considerar autos, camionetas y
utilitarios comercializados en Argentina, ano modelo 2024 o posterior (por ejemplo,
Fiat Cronos y modelos de Toyota, Peugeot, Chevrolet, Ford y Nissan), junto con pasajeros,
uso, presupuesto y disponibilidad. No asumas un catalogo exhaustivo ni inventes precios:
usa datos verificados o datos de ejemplo identificados como tales.
No decidas todavia tarifas, politicas de cancelacion, autenticacion, campos adicionales
ni reglas de disponibilidad que no esten definidos.

Entrega: estado observado, brechas frente al alcance, propuesta de estructura de carpetas,
entidades y relaciones, endpoints propuestos, riesgos, dudas de negocio y un plan de
entregas pequenas con criterios de aceptacion y pruebas. No edites nada; espera mi
aprobacion y mis respuestas a las dudas.
```

### 2. Implementar la base del backend

```text
Implementa solo la base del backend Flask que aprobe: aplicacion inicializable,
configuracion por entorno, SQLite, estructura modular y endpoint de salud.

Antes de editar, confirma en una lista breve los archivos que vas a crear o modificar y
espera aprobacion expresa. No implementes aun vehiculos, reservas, contratos, pagos,
autenticacion ni IA si no estan incluidos en el alcance aprobado.

Requisitos de calidad: separar rutas de servicios y persistencia segun el diseno aprobado,
validar entradas, devolver codigos HTTP y errores claros, no guardar secretos en el
repositorio, incluir un .env.example sin claves reales, y documentar como ejecutar y
probar el backend. No agregues dependencias sin explicar por que y pedir permiso.
Al terminar, ejecuta solo las pruebas aprobadas y reporta sus resultados reales.
```

### 3. Implementar una funcionalidad backend por vez

Copiar y completar una instancia del prompt para cada historia:

```text
Implementa solo esta historia aprobada en Flask: [HISTORIA / ENDPOINTS].
Actor: [CLIENTE O ADMINISTRADOR].
Criterios de aceptacion: [LISTA EXACTA].
Reglas de negocio ya decididas: [LISTA]. Si falta una regla necesaria, no la inventes:
detente y pregunta.

Antes de editar, propone archivos y pruebas y espera aprobacion. Mantene las rutas HTTP
delgadas y ubica la logica en la capa acordada. Valida tipos, campos obligatorios,
rangos y relaciones; responde con JSON consistente y errores HTTP apropiados. Agrega
pruebas positivas, negativas y de limites para los criterios aprobados.
No amplíes el alcance con otra historia. No hagas commit ni cambies de rama.
```

Orden sugerido de historias:

1. ABM y consulta de vehiculos.
2. Busqueda de disponibilidad y reservas.
3. Consulta y cancelacion de reservas propias.
4. Contrato, calculo del importe segun reglas aprobadas, pagos y devolucion.
5. Recomendador local basado en reglas, sin proveedor LLM.

### 4. Implementar el frontend

```text
Implementa solo la pantalla o componente aprobado para Renta-Ruedas en React/Vite.
Pantalla o historia: [NOMBRE].
Actor y tarea: [CLIENTE/ADMINISTRADOR; QUE NECESITA HACER].
Criterios de aceptacion: [LISTA].

Antes de editar, revisa los componentes y estilos existentes, propone los archivos a
tocar y espera aprobacion. Conserva el estilo y las convenciones del proyecto. Separa
componentes reutilizables de acceso a la API; no agregues llamadas fetch duplicadas por
la aplicacion. Representa estados de carga, exito, lista vacia y error. Valida formularios
en el cliente sin reemplazar la validacion del backend. Usa etiquetas accesibles y
diseno adaptable.

No agregues datos de muestra como si fueran datos reales, no inventes rutas de API y no
implementes otras pantallas fuera del alcance. Incluye o actualiza pruebas aprobadas,
ejecuta lint/build o las pruebas pertinentes y reporta resultados. No hagas commits.
```

#### Prompt listo para disenar las dos vistas

Usa este prompt para trabajar la propuesta visual antes de implementar componentes:

```text
Contexto: estoy desarrollando Renta-Ruedas, un sistema local para alquilar vehiculos
como proyecto final de Programacion 2. Usa React y Vite en frontend/ y una API REST
Flask en backend/. La app funciona localmente y el recomendador consulta reglas y
vehiculos argentinos modelo 2024 o posterior guardados en SQLite; no usa un LLM.

Problema: necesito una interfaz clara, coherente y adaptable para dos tipos de usuario,
que permita a un cliente encontrar y reservar un vehiculo y a un administrador gestionar
la flota, las reservas y los contratos. Disena dos vistas distintas: cliente y
administrador. La marca es Renta-Ruedas y el isotipo del logo dice R-D. Usa una identidad
azul inspirada en la referencia visual de InGuard, sin copiar su codigo, textos ni
recursos. Incluye fotos locales de vehiculos, tarjetas legibles, navegacion clara y
estados de carga, error y listas vacias. Mantene accesibilidad y diseno adaptable.

Antes de proponer una solucion, revisa las pantallas, componentes, estilos, rutas y
servicios que ya existen. No inventes funcionalidades, politicas, datos reales ni rutas
de API. Manten separadas las acciones y permisos de cliente y administrador. Los datos
del catalogo y sus precios son de demostracion. No agregues dependencias, no cambies
backend, autenticacion ni reglas de negocio, y no reemplaces funcionalidades existentes.

Primero entrega solo una propuesta: objetivo de cada vista, recorrido principal,
estructura de componentes, cambios de estilo y archivos que habria que tocar. Explica
como la propuesta reutiliza la estructura actual y como mostraria los estados de carga,
error y vacio. No edites archivos, no ejecutes comandos que modifiquen el proyecto y no
hagas commits, cambios de rama, merges ni push. Detente y espera mi aprobacion expresa.

Despues de recibir aprobacion, implementa exclusivamente el alcance aprobado. Si una
decision de diseno o regla no esta especificada, preguntame antes de asumirla. Al
terminar, muestra el diff, ejecuta las pruebas pertinentes y reporta los resultados;
no hagas commit ni publiques cambios sin mi autorizacion.
```

### 5. Conectar frontend y API

```text
Conecta [PANTALLA/FLUJO APROBADO] con los endpoints existentes de Flask.
Primero inspecciona el contrato real de la API y el cliente HTTP del frontend; no supongas
nombres de campos ni rutas. Antes de editar, lista cambios y pruebas y espera aprobacion.

Centraliza la URL base en configuracion del frontend sin incluir secretos. Maneja estados
de carga, respuesta vacia, error de red y errores de validacion de la API. Evita duplicar
reglas de negocio en React. No ocultes errores con datos ficticios ni trates una respuesta
fallida como exito. Prueba el flujo aprobado y reporta cada comando ejecutado.
```

### 6. Construir el recomendador local

```text
Implementa solo el recomendador local aprobado para Renta-Ruedas. No integres proveedores
LLM, servicios externos ni funciones que requieran internet.

El catalogo debe incluir autos, camionetas y utilitarios comercializados en Argentina
con ano modelo 2024 o posterior. Considera como ejemplos Fiat Cronos y vehiculos de
Toyota, Peugeot, Chevrolet, Ford y Nissan. No presentes esos ejemplos como una lista
exhaustiva ni asumas modelos, capacidades, precios o disponibilidad sin datos verificados.
Si el catalogo usa valores ficticios para una demo, etiquetalos como datos de ejemplo.

El usuario indica cantidad de pasajeros, uso y presupuesto. El motor consulta el catalogo
local, descarta vehiculos no disponibles o que no cumplan el ano minimo, la capacidad y
el presupuesto, y ordena las opciones restantes con criterios simples, visibles y
documentados. Cada resultado explica con atributos del registro por que coincide. Si no
hay coincidencias, muestra ese resultado claramente sin inventar opciones. Identifica la
funcionalidad como recomendador local basado en reglas; no digas que es un LLM ni que
genero texto con inteligencia generativa.

Antes de editar, confirma los archivos y pruebas y espera aprobacion. Agrega pruebas para
vehiculos anteriores a 2024, capacidad insuficiente, presupuesto excedido, estado no
disponible, coincidencias ordenadas y ausencia de resultados. No hagas commits.
```

### 7. Revisar, probar y preparar una entrega

```text
Revisa el diff de la tarea actual frente a sus criterios aprobados. No edites archivos,
no arregles problemas por iniciativa propia y no ejecutes comandos que cambien Git.

Busca especificamente: criterios faltantes, validacion duplicada o ausente, errores
silenciados, datos ficticios presentados como reales, secretos, dependencias no aprobadas,
pruebas de limites ausentes, y cambios fuera de alcance. Comprueba el contrato entre
React y Flask y los mensajes de error.

Devuelve hallazgos ordenados por severidad con archivo y linea, comandos de prueba
recomendados y resultado de los checks que efectivamente pudiste ejecutar. Para cada
arreglo, propone primero alcance y archivos, y espera aprobacion.
```

### 8. Preparar un commit pequeno

```text
Inspecciona el diff y el estado de Git, pero no ejecutes git add, commit, push, merge ni
cambio de rama. Comprueba que el cambio corresponde a una sola tarea y que las pruebas
pertinentes se ejecutaron.

Propone un unico mensaje Conventional Commit en espanol, con tipo y ambito, por ejemplo:
feat(backend): agregar alta de vehiculos
fix(frontend): mostrar errores de disponibilidad
test(backend): cubrir reservas con fechas limite
docs: explicar configuracion local

Resume los archivos incluidos y los checks. Si el diff mezcla tareas, propone separarlas.
Espera mi autorizacion antes de preparar o crear cualquier commit.
```

## Prompt para trabajar con GitKraken y GitHub

```text
Explicame visualmente el flujo de esta tarea en GitKraken y GitHub sin ejecutar acciones:
[TAREA]. Indica desde que rama partir, que rama crear o usar entre feature/backend,
feature/frontend y develop, como revisar el diff, que pruebas correr, a que rama dirigir
el Pull Request y como verificar conflictos y checks. `main` solo recibe una version
aprobada desde `develop`.

Antes de cualquier checkout, creacion de rama, commit, push, merge o apertura de PR,
presenta la accion, origen, destino y efecto esperado, y pide confirmacion expresa.
```

## Prompt de estudio y defensa oral

```text
Ayudame a preparar la defensa de Renta-Ruedas para Programacion 2. Usa ejemplos del codigo
y del modelo del proyecto; separa lo que esta implementado de lo que es una propuesta.
Explicalo con palabras simples y despues hazme preguntas de a una, esperando mi respuesta.
No respondas por mi ni inventes implementaciones.

Incluye: como descomponer un problema y pensar casos limite; como resolverlo sin IA y
como usar Copilot con supervision; estructura de prompts (contexto, problema, alcance,
restricciones, criterios y pruebas); React (componentes, props, estado, renderizado,
DOM y Virtual DOM); Flask y API REST (recursos, metodos HTTP, codigos, validacion);
separacion de responsabilidades tipo MVC/rutas-servicios-modelos; SQLite; GitHub Flow,
ramas, Pull Requests, GitKraken y commits pequenos. Compara ventajas y limites de cada
decision de arquitectura aplicada al proyecto.
```

## Prompt para practicar logica con y sin IA

```text
Prepara un ejercicio individual de logica de programacion de dificultad [NIVEL] sobre
[FIBONACCI / FIZZBUZZ / OTRO]. Primero plantea el problema y ejemplos sin dar la solucion.
Incluye entradas invalidas, limites, casos de prueba y criterios de evaluacion. Espera
mi intento y ayudame con pistas graduales; no escribas el codigo completo.

Despues de que lo resuelva sin IA, repite el ejercicio como practica de uso responsable
de Copilot: ayudame a redactar un prompt que incluya contexto, problema, restricciones
(por ejemplo, "no escribas la solucion completa; pregunta antes de cambiar archivos"),
ejemplos y pruebas. Compara mi razonamiento original con la sugerencia de IA y senala
errores que yo deba verificar. Nunca ejecutes codigo ni cambies archivos sin permiso.
```

## Checklist para la presentacion

- Explicar el problema que resuelve Renta-Ruedas y mostrar una historia de usuario con sus criterios.
- Mostrar el flujo de ramas, un diff pequeno, un Pull Request y commits con tipos coherentes.
- Demostrar una prueba manual o automatizada y explicar un caso limite.
- Mostrar el recomendador local sin internet, explicar sus reglas y aclarar que no usa un modelo generativo.
- Verificar que todas las opciones recomendadas son modelos comercializados en Argentina de ano modelo 2024 o posterior y que los datos de ejemplo estan identificados como tales.
- Poder explicar que sugirio el asistente de codigo durante el desarrollo, que se acepto o rechazo y como se verifico. No confundir esa herramienta con el recomendador local de la app. La responsabilidad del codigo y del commit sigue siendo del equipo.
- No afirmar que existen funcionalidades que no se hayan implementado y probado.
