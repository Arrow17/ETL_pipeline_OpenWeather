# ETL sin servidor con la API de OpenWeather y AWS S3

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![AWS Lambda](https://img.shields.io/badge/AWS-Lambda-FF9900?logo=awslambda&logoColor=white)
![Amazon S3](https://img.shields.io/badge/Amazon-S3-569A31?logo=amazons3&logoColor=white)

Pipeline ETL ligero, pensado para ejecutarse como función AWS Lambda, que consulta el clima actual de una ciudad en la API de OpenWeatherMap, conserva las métricas relevantes y guarda cada lectura como un JSON particionado en un bucket de S3.

## Qué demuestra

- Integración con una API REST con manejo de errores HTTP y de red.
- Separación clara de las etapas de extracción, transformación y carga.
- Escritura idempotente en S3 con claves particionadas por país, ciudad y marca de tiempo.
- Configuración por variables de entorno, sin credenciales en el código.
- Integración continua con GitHub Actions (lint y compilación).

## Arquitectura

```mermaid
flowchart LR
    A[EventBridge<br/>programación] --> B[AWS Lambda<br/>lambda_function.py]
    B -->|GET /weather| C[OpenWeatherMap API]
    B -->|put_object| D[(Amazon S3<br/>weather/país/ciudad/ts.json)]
```

## Estructura

```
.
├── src/lambda_function.py   # extract, transform, load y lambda_handler
├── ETL_OpenWeather.ipynb    # versión exploratoria original
├── requirements.txt
├── .env.example
└── .github/workflows/ci.yml
```

## Ejecución local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # completa OPENWEATHER_API_KEY y S3_BUCKET_NAME
python src/lambda_function.py
```

Las credenciales de AWS se toman de la configuración estándar de `boto3` (perfil local o rol de la Lambda).

## Despliegue en AWS Lambda

1. Empaqueta `src/lambda_function.py` con sus dependencias o usa una capa con `requests` y `python-dotenv`.
2. Define el handler `lambda_function.lambda_handler`.
3. Configura las variables `OPENWEATHER_API_KEY`, `S3_BUCKET_NAME` y, opcionalmente, `CITY`.
4. Da al rol de ejecución el permiso `s3:PutObject` sobre el bucket.
5. Programa la ejecución con una regla de EventBridge (por ejemplo, cada hora).

El evento puede indicar otra ciudad: `{"city": "Cusco"}`.

## Ejemplo de salida

```json
{
  "city": "Lima",
  "country": "PE",
  "timestamp": 1734200000,
  "temperature_c": 22.4,
  "humidity": 78,
  "pressure": 1013,
  "wind_speed": 4.1
}
```

## Próximos pasos

- Catalogar los JSON con AWS Glue y consultarlos con Athena.
- Añadir pruebas unitarias con respuestas simuladas de la API.
