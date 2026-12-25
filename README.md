# NovaPay Bigdata

Pipeline de Big Data de NovaPay: limpieza, transformación y análisis de datos transaccionales, con carga a MongoDB y visualización en Power BI.

## Requisitos previos

Antes de comenzar, asegúrate de tener instaladas las siguientes herramientas:

* [Python 3.10+](https://www.python.org/downloads/) instalado y disponible como `python` (o `python3`) en la terminal.
* [Git](https://git-scm.com/downloads) instalado y disponible desde la terminal.
* [Visual Studio Code](https://code.visualstudio.com/) recomendado para editar y ejecutar los scripts del proyecto.
* Una cuenta de [MongoDB Atlas](https://www.mongodb.com/atlas) si se utilizará MongoDB en la nube.
* MongoDB instalado localmente si se utilizará una instancia local.
* Una máquina virtual configurada con MongoDB si se utilizará MongoDB mediante una máquina virtual.

> **Nota:** No es necesario utilizar todas las opciones de MongoDB. El proyecto puede conectarse a MongoDB Atlas, a una instalación local de MongoDB o a una instancia de MongoDB ejecutándose dentro de una máquina virtual, dependiendo de la configuración utilizada.

## Instalación del entorno local

Sigue estos pasos para levantar el entorno de desarrollo en tu máquina.

### 1. Clonar el repositorio

```bash
git clone https://github.com/jeremik02-afk/JG360-Tech-Solution.git
cd JG360-Tech-Solution
```

### 2. Crear el entorno virtual

El proyecto utiliza un entorno virtual de Python para mantener las dependencias aisladas del resto de las instalaciones de cada integrante.

**Desde la terminal:**

```bash
python -m venv .venv
```

**Desde Visual Studio Code:**

1. Abre la carpeta del proyecto en Visual Studio Code.
2. Abre la paleta de comandos con `Ctrl + Shift + P`.
3. Selecciona **Python: Create Environment**.
4. Selecciona **Venv** como tipo de entorno.
5. Selecciona la versión de Python instalada (Python 3.10 o superior).
6. Visual Studio Code creará automáticamente la carpeta `.venv` dentro del proyecto.

### 3. Activar el entorno virtual

**macOS / Linux:**

```bash
source .venv/bin/activate
```

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows (cmd):**

```cmd
.venv\Scripts\activate.bat
```

En Visual Studio Code también puedes seleccionar el entorno desde la barra de estado o mediante **Python: Select Interpreter**, seleccionando el intérprete ubicado dentro de `.venv`.

Cuando el entorno esté activo, verás el prefijo `(.venv)` en tu terminal.

### 4. Instalar las dependencias

Con el entorno virtual activado, instala todas las dependencias del proyecto:

```bash
pip install -r requirements.txt
```

### 5. Verificar la instalación

Ejecuta el siguiente comando para comprobar que las principales dependencias del proyecto estén instaladas correctamente:

```bash
python -c "import pandas, numpy, pymongo, dotenv; print('OK: entorno listo')"
```

Si el comando imprime:

```text
OK: entorno listo
```

sin mostrar errores, las dependencias principales quedaron correctamente instaladas.

Para salir del entorno virtual en cualquier momento, ejecuta:

```bash
deactivate
```

## Demo local reproducible (sin MongoDB)

```bash
python -m pip install -r requirements-ci.txt
python -m pytest -q
python -m src.generate_dataset --rows 10000
python -m src.run_local
```

El flujo usa datos sintéticos y genera CSV limpios, estadísticas por canal y un informe JSON de calidad. GitHub Actions ejecuta las mismas comprobaciones. La ruta local no toca bases de datos externas. La arquitectura distribuida incluye un ETL PySpark, módulos Terraform de S3, IAM, Glue y Athena, y consultas SQL para Gold. Consulta la [guía de ejecución cloud](docs/operations/cloud-runbook.md). La infraestructura no se ha desplegado en AWS.

## Arquitectura AWS (documentación técnica)

- [Mapa de servicios y diagrama](docs/aws/aws-service-map.md)
- [Diseño del Data Lake, esquema e idempotencia](docs/data/data-lake-design.md)
- [Runbook AWS: validación, planificación y operación](docs/operations/cloud-runbook.md)
- [Seguridad, responsabilidades y límites](docs/security/cloud-security.md)
- [Consulta SQL de Athena](aws/athena/queries/channel_summary.sql)

GitHub Actions valida Spark 3.5.4, el servicio MongoDB desechable y los módulos Terraform de dev/prod, sin credenciales AWS. La preparación no implica despliegue ni uso de recursos cloud.

## Configuración de MongoDB

Este proyecto lee la URI de conexión a MongoDB desde la variable de entorno
`MONGO_URI`. Si no se define, se usa por defecto la conexión local
(`mongodb://localhost:27017/`).

### Configurar la variable de entorno

La variable `MONGO_URI` puede configurarse directamente en el sistema o mediante
un archivo `.env` local.

**macOS / Linux:**

```bash
export MONGO_URI='mongodb+srv://usuario:password@host/'
```

**Windows (cmd):**

```cmd
set MONGO_URI=mongodb+srv://usuario:password@host/
```

**Windows (PowerShell):**

```powershell
$env:MONGO_URI='mongodb+srv://usuario:password@host/'
```

También se puede configurar mediante un archivo `.env` en la raíz del proyecto:

```text
.env
```

Dentro del archivo:

```env
MONGO_URI=mongodb+srv://usuario:password@host/
```

Cada integrante del equipo debe crear su propio archivo `.env` de manera local.

### Conexión con MongoDB Atlas

Para utilizar MongoDB Atlas, se debe obtener la connection string desde el
cluster de MongoDB Atlas.

En MongoDB Atlas:

1. Entrar al proyecto correspondiente.
2. Seleccionar el cluster.
3. Seleccionar **Connect**.
4. Seleccionar **Drivers**.
5. Copiar la connection string proporcionada por Atlas.
6. Reemplazar `usuario`, `password` y `host` con los datos correspondientes.

La URI tendrá una estructura similar a:

```text
mongodb+srv://usuario:password@host/
```

La dirección IP desde la cual se realiza la conexión también debe estar
permitida en **Network Access** de MongoDB Atlas.

### Conexión con MongoDB local

Si MongoDB está instalado y ejecutándose directamente en la computadora,
se puede utilizar la conexión local:

```text
mongodb://localhost:27017/
```

En este caso, el archivo `.env` puede contener:

```env
MONGO_URI=mongodb://localhost:27017/
```

MongoDB debe estar ejecutándose en el puerto `27017`.

### Conexión con MongoDB en una máquina virtual

También se puede utilizar MongoDB ejecutándose dentro de una máquina virtual.

En esta configuración, MongoDB se ejecuta dentro de un contenedor de MongoDB
en la máquina virtual y el puerto `27017` se expone para permitir conexiones
desde la computadora donde se ejecuta el proyecto.

En lugar de utilizar `localhost`, se debe utilizar la dirección IP de la
máquina virtual:

```text
MONGO_URI=mongodb://IP_DE_LA_MAQUINA_VIRTUAL:27017/
```

Por ejemplo:

```text
MONGO_URI=mongodb://192.168.56.101:27017/
```

La dirección IP debe corresponder a la máquina virtual y ser accesible desde
la computadora donde se ejecuta el proyecto.

La máquina virtual y el contenedor de MongoDB deben estar ejecutándose antes
de iniciar el pipeline.

**Importante:** nunca subas credenciales reales al repositorio. Usa esta
variable de entorno localmente y variables protegidas de GitLab CI/CD
(Settings → CI/CD → Variables) para el pipeline.

El archivo `.env` está incluido en `.gitignore`, por lo que no debe subirse
al repositorio.

## Estructura del proyecto

```text
novaplay-bigdata/
├── src/                    # Scripts de limpieza, transformación y análisis
├── data/                   # Datos crudos y procesados (no versionados)
├── output/                 # Resultados generados por los scripts (no versionados)
├── mongo/                  # Scripts, esquema e índices de MongoDB
├── powerbi/                # Recursos, modelo y documentación de Power BI
├── docs/                   # Documentación adicional, diseños y capturas
├── web/                    # Aplicación web
│   ├── static/             # Archivos estáticos de la aplicación web
│   └── templates/          # Plantillas HTML de la aplicación web
├── .gitignore              # Archivos y carpetas ignorados por Git
├── CONTRIBUTING.md         # Guía de contribución y convenciones del proyecto
├── README.md               # Documentación principal del proyecto
└── requirements.txt        # Dependencias de Python
```

## Contribuir

Antes de abrir un Merge Request, revisa la [guía de contribución](CONTRIBUTING.md), que define convenciones de nomenclatura, flujo de ramas y formato de commits.
