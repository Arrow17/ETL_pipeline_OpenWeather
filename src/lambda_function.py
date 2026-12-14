import json
import os

import boto3
import requests
from botocore.exceptions import BotoCoreError, ClientError
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://api.openweathermap.org/data/2.5/weather"
API_KEY = os.getenv("OPENWEATHER_API_KEY")
BUCKET = os.getenv("S3_BUCKET_NAME")
CITY = os.getenv("CITY", "Lima")


def extract(city: str) -> dict:
    response = requests.get(API_URL, params={"q": city, "appid": API_KEY, "units": "metric"}, timeout=10)
    response.raise_for_status()
    return response.json()


def transform(payload: dict) -> dict:
    return {
        "city": payload["name"],
        "country": payload["sys"]["country"],
        "timestamp": payload["dt"],
        "temperature_c": payload["main"]["temp"],
        "humidity": payload["main"]["humidity"],
        "pressure": payload["main"]["pressure"],
        "wind_speed": payload["wind"]["speed"],
    }


def load(record: dict, bucket: str) -> str:
    key = f"weather/{record['country']}/{record['city']}/{record['timestamp']}.json"
    boto3.client("s3").put_object(
        Bucket=bucket,
        Key=key,
        Body=json.dumps(record),
        ContentType="application/json",
    )
    return key


def lambda_handler(event, context):
    city = (event or {}).get("city", CITY)
    try:
        key = load(transform(extract(city)), BUCKET)
        return {"statusCode": 200, "body": f"s3://{BUCKET}/{key}"}
    except requests.HTTPError as e:
        return {"statusCode": e.response.status_code, "body": f"OpenWeather HTTP error: {e}"}
    except requests.RequestException as e:
        return {"statusCode": 502, "body": f"OpenWeather request failed: {e}"}
    except (ClientError, BotoCoreError) as e:
        return {"statusCode": 500, "body": f"S3 error: {e}"}
    except KeyError as e:
        return {"statusCode": 500, "body": f"Unexpected payload, missing field: {e}"}


if __name__ == "__main__":
    print(lambda_handler({}, None))
