from datetime import datetime
from fastapi import FastAPI, status, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel,Field

carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
]

app = FastAPI()
class CreateCarriers(BaseModel):
    code:str
    name:str
    max_weight_capacity:int =Field(ge=1)
    status:str
shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]
class CreateShipments(BaseModel):
    carrier_id:int
    order_reference:str
    total_weight:int
    dispatch_date:datetime
    shift:str
@app.get("/carriers")
def get_carriers():
    return carriers
@app.post('/carriers')
def add_carriers(carrier:CreateCarriers):
    existing = next((c for c in carriers if c['code'] == carrier.code), None)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Mã đối tác đã tồn tại")
    if len(carrier.name.strip())<3:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Độ dài không hợp lệ')
    if carrier.status.upper() not in ['ACTIVE', 'INACTIVE', 'SUSPENDED']:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    new_carier={
        'id':len(carriers)+1,
        'name':carrier.name,
        'status':carrier.status.upper(),
        'max_weight_capacity':carrier.max_weight_capacity,
        'code':carrier.code
    }
    carriers.append(new_carier)
    return new_carier
@app.get("/carriers/{carrier_id}")
def get_carrier_by_id(carrier_id:int):
    found= next((c for c in carriers if c['id']==carrier_id),None)
    if not found:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")
    return {'message':'Tìm thấy sản phẩm',
            "data":found}
@app.put('/carriers/{carrier_id}')
def update_carrier(carrier_id:int,carrier:CreateCarriers):
    found= next((c for c in carriers if c['id']==carrier_id),None)
    if not found:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")
    duplicate=next((c for c in carriers if c['id']!=carrier_id and c['code']==carrier.code),None)
    if duplicate:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Mã đối tác đã tồn tại")
    if len(carrier.name.strip())<3:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Độ dài không hợp lệ')
    if carrier.status.upper() not in ['ACTIVE', 'INACTIVE', 'SUSPENDED']:
        raise HTTPException(status_code=400, detail="Invalid status")
    found['status']=carrier.status.upper()
    found['name']=carrier.name
    found['max_weight_capacity']=carrier.max_weight_capacity
    found['code']=carrier.code
    return {'message': 'Cập nhật thành công', 'data': found}
@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id:int):
    found= next((c for c in carriers if c['id']==carrier_id),None)
    if not found:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")
    carriers.remove(found)
    return{'message':"Delete successful"}
@app.post('/shipments')
def add_ship(shipment:CreateShipments):
    carrier = next((c for c in carriers if c['id'] == shipment.carrier_id), None)
    if not carrier:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Carrier not found")
    if carrier['status'] != 'ACTIVE':
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Đối tác vận chuyển không hoạt động")

    if shipment.total_weight <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Khối lượng phải lớn hơn 0")
    if shipment.total_weight > carrier['max_weight_capacity']:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Khối lượng vượt quá năng lực vận chuyển")

    if shipment.shift.upper() not in ['MORNING', 'AFTERNOON', 'NIGHT']:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Ca làm việc không hợp lệ")

    conflict = next((
        s for s in shipments
        if s['carrier_id'] == shipment.carrier_id
        and s['dispatch_date'] == shipment.dispatch_date.strftime("%Y-%m-%d") 
        and s['shift'] == shipment.shift.upper()
    ), None)
    if conflict:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Đối tác đã có lịch trong ca này")

    new_shipment = {
        "id": len(shipments) + 1,
        "carrier_id": shipment.carrier_id,
        "order_reference": shipment.order_reference,
        "total_weight": shipment.total_weight,
        "dispatch_date": shipment.dispatch_date,
        "shift": shipment.shift.upper()
    }
    shipments.append(new_shipment)
    return new_shipment
@app.get('/shipments')
def get_shipments():
    return shipments
