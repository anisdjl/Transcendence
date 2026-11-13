from pydantic import BaseModel, ConfigDict


class OfferPerContractOut(BaseModel):
    contract_type_id: int | None
    contract_type: str
    total: int


class ContractTypeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class StudentContractTypeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    contract_type: ContractTypeOut
