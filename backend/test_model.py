from app.services.prediction_service import PredictionService

# Test beberapa comment innocent
test_cases = [
    ('ok', 'Innocent'),
    ('wuu', 'Innocent'),
    ('👍👍👍👍', 'Innocent emoji'),
    ('geloo', 'Innocent typo/slang'),
    ('Ses Yola menggoda', 'Innocent - artist name'),
    ('Akhirnya aaaaaaaaaa nemuGaruda Ho ki dapet maxwin bet 2rb😎', 'JUDOL - should catch'),
    ('Akhhh cakeppp sihhGaru da Ho ki gacor parah, gag sabar di tf wedean nya😊', 'JUDOL - should catch'),
]

PredictionService.load_model()

print("Model Type:", type(PredictionService._model).__name__)
print("\nTesting predictions:")
print("="*80)

for text, description in test_cases:
    pred, conf = PredictionService.predict(text)
    print(f'\nText: "{text}"')
    print(f'Description: {description}')
    print(f'Prediction: {pred}, Confidence: {conf:.4f}')
