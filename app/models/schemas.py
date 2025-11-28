from pydantic import BaseModel
from typing import List, Optional


class TranscribeResponse(BaseModel):
    texto: str
    duracion_segundos: Optional[float] = None


class ItemPresupuesto(BaseModel):
    item: str
    precio: float
    descripcion: str


class CaracteristicasDetectadas(BaseModel):
    paginas: int
    funcionalidades: List[str]
    integraciones: List[str]
    tipo_sitio: Optional[str] = None
    precio_tipo_sitio: Optional[float] = None
    complejidad_diseno: Optional[str] = None


class PresupuestoDetalle(BaseModel):
    precio_total: float
    moneda: str
    desglose: List[ItemPresupuesto]


class PresupuestoRequest(BaseModel):
    texto: str


class PresupuestoResponse(BaseModel):
    texto_transcrito: str
    presupuesto: PresupuestoDetalle
    texto_descriptivo: str
    caracteristicas_detectadas: CaracteristicasDetectadas

