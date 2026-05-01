from typing import Optional, List, Dict, Any
from datetime import date, timedelta
from flask import current_app

from app import db
from app.models import OutfitCalendar, Clothing
from app.utils.exceptions import (
    NotFoundException, ValidationException, DatabaseException
)


class CalendarService:
    
    @staticmethod
    def get_calendar_for_month(year: int, month: int) -> Dict[str, Any]:
        from calendar import monthrange
        
        try:
            first_day = date(year, month, 1)
            _, days_in_month = monthrange(year, month, 1)
            last_day = date(year, month, days_in_month)
        except ValueError as e:
            raise ValidationException(message=f'Invalid date: {year}-{month}')
        
        outfits = OutfitCalendar.get_by_date_range(first_day, last_day)
        
        outfit_dict = {}
        for outfit in outfits:
            outfit_dict[outfit.date.day] = outfit
        
        prev_month = month - 1 if month > 1 else 12
        prev_year = year if month > 1 else year - 1
        next_month = month + 1 if month < 12 else 1
        next_year = year if month < 12 else year + 1
        
        return {
            'year': year,
            'month': month,
            'today': date.today(),
            'first_day': first_day,
            'last_day': last_day,
            'days_in_month': days_in_month,
            'outfits': outfit_dict,
            'prev_month': prev_month,
            'prev_year': prev_year,
            'next_month': next_month,
            'next_year': next_year
        }
    
    @staticmethod
    def get_outfit_by_id(outfit_id: int) -> OutfitCalendar:
        return OutfitCalendar.get_by_id(outfit_id)
    
    @staticmethod
    def get_outfit_by_date(outfit_date: date) -> Optional[OutfitCalendar]:
        return OutfitCalendar.get_by_date(outfit_date)
    
    @staticmethod
    def create_outfit(
        outfit_date: date,
        description: Optional[str] = None,
        clothes_ids: Optional[List[int]] = None
    ) -> OutfitCalendar:
        if not outfit_date:
            raise ValidationException(message='Date is required')
        
        existing = OutfitCalendar.get_by_date(outfit_date)
        if existing:
            raise ValidationException(
                message=f'Outfit already exists for date {outfit_date}',
                details={'date': outfit_date.isoformat()}
            )
        
        clothes_ids_str = ','.join(str(cid) for cid in clothes_ids) if clothes_ids else ''
        
        outfit = OutfitCalendar(
            date=outfit_date,
            description=description,
            clothes_ids=clothes_ids_str
        )
        
        outfit.save()
        return outfit
    
    @staticmethod
    def update_outfit(
        outfit_id: int,
        outfit_date: Optional[date] = None,
        description: Optional[str] = None,
        clothes_ids: Optional[List[int]] = None
    ) -> OutfitCalendar:
        outfit = OutfitCalendar.get_by_id(outfit_id)
        
        if outfit_date:
            existing = OutfitCalendar.get_by_date(outfit_date)
            if existing and existing.id != outfit_id:
                raise ValidationException(
                    message=f'Another outfit already exists for date {outfit_date}',
                    details={'date': outfit_date.isoformat()}
                )
            outfit.date = outfit_date
        
        if description is not None:
            outfit.description = description
        
        if clothes_ids is not None:
            outfit.clothes_ids = ','.join(str(cid) for cid in clothes_ids) if clothes_ids else ''
        
        outfit.save()
        return outfit
    
    @staticmethod
    def delete_outfit(outfit_id: int) -> None:
        outfit = OutfitCalendar.get_by_id(outfit_id)
        outfit.delete()
    
    @staticmethod
    def get_outfit_clothes(outfit: OutfitCalendar) -> List[Clothing]:
        return outfit.get_clothes()
    
    @staticmethod
    def get_outfits_for_date_range(start_date: date, end_date: date) -> List[OutfitCalendar]:
        return OutfitCalendar.get_by_date_range(start_date, end_date)
    
    @staticmethod
    def get_available_clothes() -> List[Clothing]:
        return Clothing.get_all(include_unused=False)
    
    @staticmethod
    def save_outfit_from_recommendation(
        outfit_date: date,
        outfit_items: List[Dict[str, Any]],
        description: Optional[str] = None
    ) -> OutfitCalendar:
        clothes_ids = [item.get('id') for item in outfit_items if item.get('id')]
        
        if not description:
            item_names = [item.get('name', 'Unknown') for item in outfit_items[:3]]
            description = f"穿搭: {', '.join(item_names)}"
        
        return CalendarService.create_outfit(
            outfit_date=outfit_date,
            description=description,
            clothes_ids=clothes_ids
        )
    
    @staticmethod
    def get_outfit_statistics() -> Dict[str, Any]:
        from sqlalchemy import func
        
        try:
            total = OutfitCalendar.query.count()
            
            current_year = date.today().year
            current_month = date.today().month
            
            this_month_start = date(current_year, current_month, 1)
            if current_month < 12:
                next_month_start = date(current_year, current_month + 1, 1)
            else:
                next_month_start = date(current_year + 1, 1, 1)
            
            this_month = OutfitCalendar.query.filter(
                OutfitCalendar.date >= this_month_start,
                OutfitCalendar.date < next_month_start
            ).count()
            
            return {
                'total_outfits': total,
                'this_month_outfits': this_month,
            }
        except Exception as e:
            current_app.logger.error(f'Failed to get outfit statistics: {str(e)}')
            return {
                'total_outfits': 0,
                'this_month_outfits': 0,
            }
