"""
Моделі даних для бота
"""
from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class User:
    """Модель користувача"""
    phone: str
    name: Optional[str] = None
    email: Optional[str] = None
    problem_area: Optional[str] = None
    status: str = 'lead'
    registration_date: Optional[datetime] = None
    last_interaction: Optional[datetime] = None
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None
    course_day_back: int = 0
    course_day_neck: int = 0
    has_back_access: bool = False
    has_neck_access: bool = False
    payment_amount: float = 0.0
    funnel_type: str = 'long'
    tags: Optional[str] = None
    
    @classmethod
    def from_db_row(cls, row: tuple) -> 'User':
        """Створює User з рядка БД"""
        if not row:
            return None
        
        return cls(
            phone=row[0] if len(row) > 0 else '',
            name=row[1] if len(row) > 1 else None,
            email=row[2] if len(row) > 2 else None,
            problem_area=row[3] if len(row) > 3 else None,
            status=row[4] if len(row) > 4 else 'lead',
            registration_date=row[5] if len(row) > 5 else None,
            last_interaction=row[6] if len(row) > 6 else None,
            utm_source=row[7] if len(row) > 7 else None,
            utm_medium=row[8] if len(row) > 8 else None,
            utm_campaign=row[9] if len(row) > 9 else None,
            course_day_back=row[10] if len(row) > 10 else 0,
            course_day_neck=row[11] if len(row) > 11 else 0,
            has_back_access=bool(row[12]) if len(row) > 12 else False,
            has_neck_access=bool(row[13]) if len(row) > 13 else False,
            payment_amount=row[14] if len(row) > 14 else 0.0,
            funnel_type=row[15] if len(row) > 15 else 'long',
            tags=row[16] if len(row) > 16 else None
        )

@dataclass
class Lesson:
    """Модель уроку"""
    id: Optional[int] = None
    course: str = ''
    day: int = 0
    title: Optional[str] = None
    video_url: Optional[str] = None
    content: Optional[str] = None
    created_at: Optional[datetime] = None
    
    @classmethod
    def from_db_row(cls, row: tuple) -> 'Lesson':
        """Створює Lesson з рядка БД"""
        if not row:
            return None
        
        return cls(
            id=row[0] if len(row) > 0 else None,
            course=row[1] if len(row) > 1 else '',
            day=row[2] if len(row) > 2 else 0,
            title=row[3] if len(row) > 3 else None,
            video_url=row[4] if len(row) > 4 else None,
            content=row[5] if len(row) > 5 else None,
            created_at=row[6] if len(row) > 6 else None
        )

