import boto3

rekognition = boto3.client('rekognition', region_name='us-east-1')

def detect_labels(image_bytes: bytes, max_labels: int = 10) -> list:
    response = rekognition.detect_labels(
        Image={'Bytes': image_bytes},
        MaxLabels=max_labels,
        MinConfidence=75.0
    )
    return response.get('Labels', [])

def detect_moderation_labels(image_bytes: bytes) -> list:
    response = rekognition.detect_moderation_labels(
        Image={'Bytes': image_bytes},
        MinConfidence=75.0
    )
    return response.get('ModerationLabels', [])
