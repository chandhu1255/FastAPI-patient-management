from fastapi import FastAPI , Path ,HTTPException, Query
from pydantic import BaseModel,Field,computed_field
from typing import Annotated,Literal,Optional
from fastapi.responses import JSONResponse


import json

app =FastAPI()

class patient(BaseModel):
    id:Annotated[str,Field(...,description="ID of the Patient",examples=['P001'])]
    name:Annotated[str,Field(...,title='Patient Name',description='Name of the Patient')]
    age:Annotated[int,Field(...,gt=0,lt=100,description='Age of the Patient')]
    city:Annotated[str,Field(...,description='Name of the city where patient is living')]
    gender:Annotated[Literal['Male','Female','Others'],Field(...,description=('Gender of the Patient'))]
    height:Annotated[float,Field(...,description="Height of the patient")]
    weight:Annotated[float,Field(...,description='Weight of the patient')]


    @computed_field
    @property
    def BMI(self)->float:
        bmi=round(self.weight/(self.height**2),2)
        return bmi
    
    @computed_field
    @property
    def verdict(self)->str:
        if self.BMI  < 18.5:
            return 'Underweight'
        elif self.BMI < 25:
            return 'Normal'
        elif self.BMI < 30:
            return 'Overweight'
        else:
            return 'Obese'
        
class patient_update(BaseModel):
    name:Annotated[Optional[str],Field(None,title='Patient Name')]
    age:Annotated[Optional[int],Field(default=None,gt=0,lt=120)]
    city:Annotated[Optional[str],Field(default=None)]
    gender:Annotated[Optional[Literal["Male","Female","Others"]],Field(default=None)]
    height:Annotated[Optional[float],Field(default=None,gt=0)]
    weight:Annotated[Optional[float],Field(default=None,gt=0)]

def load_data():
    with open("patients.json", "r") as f:
        data=json.load(f)
    return data

def save_data(data):
    with open("patients.json", "w") as f:
        json.dump(data,f)

@app.get("/")
def Hello():
    return {"Message" : "Patents Management System API"}

@app.get("/about")
def about():

    return {"Message" : "A Fully Functional Patents Management System using FastAPI"}

@app.get("/view")
def view():
    data=load_data()
    return data

@app.get("/patients/{patient_id}")
def view_patients(patient_id : str= Path(..., description="ID of Patients", example="P001")):
    # Load Data
    data=load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail='Patient Not Found..!')


@app.get("/sort")
def sort_patients(sort_by: str=Query(..., description='sort on the basis of Height, Weight, BMI'), order: str=Query('asc', description='sort in asc or dsc')):
# Selecting valid fields for sorting
    valid_fields=['height','weight','bmi']

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400,detail=f"Invalid field select from {valid_fields}")
    
    if order not in ['asc','dsc']:
        raise HTTPException(status_code=400, detail='Invalid input')
    
    data=load_data()
    # Sorting the data based on the selected field and order
    sort_order=True if order=='dsc' else False
    
    sorted_data=sorted(data.values(),key=lambda x :x.get(sort_by,0),reverse=sort_order)

    return sorted_data

@app.post("/create")
def create_patient(patient:patient):
    # Load Existing Data
    data=load_data()

    #check if patient is already exsisting
    if patient.id in data:
        raise HTTPException(status_code=400,detail='Patient already exsists')
    
    # New patient add to database
    data[patient.id]=patient.model_dump(exclude=['id'])

    # save new data  into json file
    save_data(data)

    return JSONResponse(status_code=201, content={"Message": "Patient Created Successfully"})

@app.put("/edit/{patient_id}")
def edit_patient(patient_id:str,Patient2:patient_update):
    #load exsisting data
    data=load_data()
    #check if patient already exsists
    if patient_id not in data:
        raise HTTPException(status_code=404,detail="Patient Not found")
    
    #update Patient data
    exsisting_patient=data[patient_id]
    updated_patient=Patient2.model_dump(exclude_unset=True)

    for key,value in updated_patient.items():
        exsisting_patient[key]=value

    exsisting_patient["id"]=patient_id
    Patient_pydantic_obj=patient(**exsisting_patient)
    data[patient_id]=Patient_pydantic_obj.model_dump(exclude='id')

    save_data(data)
    return JSONResponse(status_code=200, content={"Message": "Patient Updated Successfully"})

@app.delete("/delete/{patient_id}")
def delete_patient(patient_id:str):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,detail="Patient Not found")
    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code=200,content={"Message":"Patient Dleted"})

