from pydantic import BaseModel, Field, field_validator
from fastapi import Form
from typing import Annotated

def parse_csv(value: str | None) -> list[str]:
    """Парсит строку с CSV форматом в список строк"""
    if not value:
        return []
    return [x.strip() for x in value.split(",") if x.strip()]

class ObjectGroupMini(BaseModel):
    id: str = Field(..., min_length=1, max_length=128)
    display_name: str | None = Field(default=None, min_length=1, max_length=255)
    
class UserIn(BaseModel):
    """Базовая модель для входящих данных пользователя"""
    login_name: str = Field(..., min_length=1, max_length=32)
    password: str = Field(..., min_length=1, max_length=255)
    email: str = Field(..., min_length=3, max_length=250)
    display_name: str = Field(..., min_length=1, max_length=64)
    
    first_name: str = Field(default="", max_length=64)
    last_name: str = Field(default="", max_length=64)
    middle_name: str = Field(default="", max_length=64)
    
    company: str = Field(default="", max_length=64)
    branch: str = Field(default="", max_length=64)
    address: str = Field(default="", max_length=128)
    department: str = Field(default="", max_length=64)
    job_title: str = Field(default="", max_length=64)
    manager: str = Field(default="", max_length=64)
    
    mobile_phone: str = Field(default="", max_length=50)
    work_phone: str = Field(default="", max_length=50)
    home_phone: str = Field(default="", max_length=50)
    
    is_active: int = Field(default=1, ge=0, le=1)
    groups: list[str] = Field(default_factory=list)  # список ID групп
    
    
class UserCreate(UserIn):
    """Модель для создания пользователя с формой"""
    @classmethod
    def as_form(
        cls,
        # Основные обязательные поля
        login_name: str = Form(..., min_length=1, max_length=32),
        password: str = Form(..., min_length=1, max_length=255),
        email: str = Form(..., min_length=3, max_length=250),
        display_name: str = Form(..., min_length=1, max_length=64),
        
        # Личные данные
        first_name: str = Form(""),
        last_name: str = Form(""),
        middle_name: str = Form(""),
        
        # Рабочие данные
        company: str = Form(""),
        branch: str = Form(""),
        address: str = Form(""),
        department: str = Form(""),
        job_title: str = Form(""),
        manager: str = Form(""),
        
        # Контакты
        mobile_phone: str = Form(""),
        work_phone: str = Form(""),
        home_phone: str = Form(""),
        
        # Настройки
        is_active: int = Form(1, ge=0, le=1),
        groups: Annotated[list[str] | None, Form()] = None,
        # groups_input можно убрать или оставить для старого инпута:
        groups_input: str = Form(""),
    ) -> "UserCreate":
        """Создает модель из данных формы"""
        # Используем groups или groups_input
        groups_value = groups or groups_input
        groups_list = groups if groups is not None else parse_csv(groups_input)
        return cls(
            login_name=login_name.strip(),
            password=password,
            email=email.strip(),
            display_name=display_name.strip(),
            first_name=first_name.strip(),
            last_name=last_name.strip(),
            middle_name=middle_name.strip(),
            company=company.strip(),
            branch=branch.strip(),
            address=address.strip(),
            department=department.strip(),
            job_title=job_title.strip(),
            manager=manager.strip(),
            mobile_phone=mobile_phone.strip(),
            work_phone=work_phone.strip(),
            home_phone=home_phone.strip(),
            is_active=is_active,
            groups=groups_list,
        )

class UserPatchIn(BaseModel):
    """Модель для частичного обновления пользователя"""
    # Пароль - опциональный при обновлении
    password: str | None = Field(default=None, min_length=1, max_length=255)
    
    # Основные данные
    email: str | None = Field(default=None, min_length=3, max_length=250)
    display_name: str | None = Field(default=None, min_length=1, max_length=64)
    
    # Личные данные
    first_name: str | None = Field(default=None, max_length=64)
    last_name: str | None = Field(default=None, max_length=64)
    middle_name: str | None = Field(default=None, max_length=64)
    
    # Рабочие данные
    company: str | None = Field(default=None, max_length=64)
    branch: str | None = Field(default=None, max_length=64)
    address: str | None = Field(default=None, max_length=128)
    department: str | None = Field(default=None, max_length=64)
    job_title: str | None = Field(default=None, max_length=64)
    manager: str | None = Field(default=None, max_length=64)
    
    # Контакты
    mobile_phone: str | None = Field(default=None, max_length=50)
    work_phone: str | None = Field(default=None, max_length=50)
    home_phone: str | None = Field(default=None, max_length=50)
    
    # Настройки
    is_active: int | None = Field(default=None, ge=0, le=1)
    groups: list[str] | None = None  # список ID групп
   
    
    @classmethod
    def as_form(
        cls,
        # Основные данные
        password: str | None = Form(None),
        email: str | None = Form(None),
        display_name: str | None = Form(None),
        
        # Личные данные
        first_name: str | None = Form(None),
        last_name: str | None = Form(None),
        middle_name: str | None = Form(None),
        
        # Рабочие данные
        company: str | None = Form(None),
        branch: str | None = Form(None),
        address: str | None = Form(None),
        department: str | None = Form(None),
        job_title: str | None = Form(None),
        manager: str | None = Form(None),
        
        # Контакты
        mobile_phone: str | None = Form(None),
        work_phone: str | None = Form(None),
        home_phone: str | None = Form(None),
        
        # Настройки
        is_active: int | None = Form(None, ge=0, le=1),
        groups: Annotated[list[str] | None, Form()] = None,
        groups_input: str | None = Form(None),
    ) -> "UserPatchIn":
        """Создает модель для частичного обновления из данных формы"""
        # Используем groups или groups_input
        groups_value = groups or groups_input
        
        # Обработка опциональных полей - если пустая строка, то None
        def clean_value(value: str | None) -> str | None:
            if value is None or value == "":
                return None
            return value.strip()
        
        def clean_int(value: int | None) -> int | None:
            if value is None:
                return None
            return value
        
        def clean_groups(v: str | None) -> list[str] | None:
            if v is None or v.strip() == "":
                return None
            return parse_csv(v)
        def clean_groups_list(v: list[str] | None) -> list[str] | None:
            if v is None:
                return None
            out = [x.strip() for x in v if x and x.strip()]
            return out
        groups_list = clean_groups_list(groups)
        if groups_list is None:
            groups_list = clean_groups(groups_input)  # твой CSV fallback    
                
        return cls(
            password=clean_value(password),
            email=clean_value(email),
            display_name=clean_value(display_name),
            first_name=clean_value(first_name),
            last_name=clean_value(last_name),
            middle_name=clean_value(middle_name),
            company=clean_value(company),
            branch=clean_value(branch),
            address=clean_value(address),
            department=clean_value(department),
            job_title=clean_value(job_title),
            manager=clean_value(manager),
            mobile_phone=clean_value(mobile_phone),
            work_phone=clean_value(work_phone),
            home_phone=clean_value(home_phone),
            is_active=clean_int(is_active),
            groups=groups_list,
        )
        
class UserOut(BaseModel):
    """Модель для исходящих данных пользователя"""
    id: str
    uid: str | None = None
    avatar: str | None = None
    
    login_name: str
    email: str
    display_name: str
    
    first_name: str = ""
    last_name: str = ""
    middle_name: str = ""
    
    company: str = ""
    branch: str = ""
    address: str = ""
    department: str = ""
    job_title: str = ""
    manager: str = ""
    
    groups: list[str] = Field(default_factory=list)  # список ID групп
    
    
    mobile_phone: str = ""
    work_phone: str = ""
    home_phone: str = ""
    
    is_active: int = 1
    status: int = 0
    @field_validator("groups", mode="before")
    @classmethod
    def normalize_groups(cls, v):
        if not v:
            return []
        if isinstance(v, list):
            out = []
            for g in v:
                if isinstance(g, str):
                    out.append(g)
                elif isinstance(g, dict) and "id" in g:
                    out.append(str(g["id"]))
                elif hasattr(g, "id"):
                    out.append(str(g.id))
            return out
        return []