from fastapi import FastAPI
import joblib
import uvicorn
from pydantic import BaseModel

avocado_router = FastAPI()

scaler = joblib.load('scalerAv.pkl')
log_model = joblib.load('log_model.pkl')


class AvocadoSchema(BaseModel):
    firmness: float
    hue: int
    saturation: int
    brightness: int
    sound_db: int
    weight_g: int
    size_cm3: int
    color_category: str

@avocado_router.post('/predict/')
async def avocado_predicted(avocado: AvocadoSchema):
    avocado_dict = avocado.dict()

    new_color_category = avocado_dict.pop('color_category')

    color1or_0 = [
        1 if new_color_category == 'dark green' else 0,
        1 if new_color_category == 'green' else 0,
        1 if new_color_category == 'purple' else 0
    ]

    features = list(avocado_dict.values()) + color1or_0

    scaled_data = scaler.transform([features])
    pred = log_model.predict(scaled_data)[0]

    reverse_map = {0: 'hard', 1: 'pre-conditioned', 2: 'breaking', 3: 'firm-ripe', 4: 'ripe'}

    return {'predict': reverse_map[int(pred)]}


if __name__ == '__main__':
    uvicorn.run(avocado_router,host= '127.0.0.1', port=8000)