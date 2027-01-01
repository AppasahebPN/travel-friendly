"""TripWise AI — Trip, Expense, Checklist, Feedback, and BookingClick Repository."""

from __future__ import annotations

import secrets
from typing import List, Optional

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.models import (
    BookingClick,
    Feedback,
    Trip,
    TripChecklistItem,
    TripDay,
    TripExpense,
    TripItem,
)


class TripRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_trip(
        self,
        *,
        title: str,
        origin_name: str,
        destination_id: Optional[int],
        duration_days: int,
        traveler_count: int,
        budget_amount_paise: int,
        budget_basis: str,
        pace: str = "moderate",
        status: str = "saved",
        itinerary_data: Optional[dict] = None,
        total_estimated_cost_paise: Optional[int] = None,
        user_id: Optional[int] = None,
        guest_token: Optional[str] = None,
        client_trip_id: Optional[str] = None,
    ) -> Trip:
        # Deduplicate offline sync retries by client_trip_id when provided
        if client_trip_id:
            existing_stmt = select(Trip).where(Trip.client_trip_id == client_trip_id)
            if user_id is not None:
                existing_stmt = existing_stmt.where(Trip.user_id == user_id)
            elif guest_token:
                existing_stmt = existing_stmt.where(Trip.user_id.is_(None), Trip.guest_token == guest_token)
            else:
                raise ValueError("Missing trip owner")
            existing = (await self.db.execute(existing_stmt)).scalar_one_or_none()
            if existing:
                return await self.get_trip_by_id(existing.id)  # type: ignore[return-value]

        trip = Trip(
            user_id=user_id,
            guest_token=guest_token,
            title=title,
            origin_name=origin_name,
            destination_id=destination_id,
            duration_days=duration_days,
            traveler_count=traveler_count,
            budget_amount_paise=budget_amount_paise,
            budget_basis=budget_basis,
            pace=pace,
            status=status,
            itinerary_data=itinerary_data,
            total_estimated_cost_paise=total_estimated_cost_paise,
            client_trip_id=client_trip_id,
        )
        self.db.add(trip)
        await self.db.flush()

        # Populate normalized trip_days & trip_items from itinerary_data if present
        if itinerary_data and isinstance(itinerary_data, dict):
            await self._sync_days_and_items(trip, itinerary_data)

        return await self.get_trip_by_id(trip.id)  # type: ignore[return-value]

    async def _sync_days_and_items(self, trip: Trip, itinerary_data: dict) -> None:
        days = itinerary_data.get("days", [])
        for day_payload in days:
            t_day = TripDay(
                trip_id=trip.id,
                day_number=day_payload.get("day_number", 1),
                title=day_payload.get("title"),
                estimated_daily_cost_paise=int(day_payload.get("daily_spend_paise", 0) or 0),
                notes=day_payload.get("theme"),
            )
            self.db.add(t_day)
            await self.db.flush()

            seq = 1
            for act in day_payload.get("activities", []):
                self.db.add(
                    TripItem(
                        trip_day_id=t_day.id,
                        item_type="attraction",
                        title=act.get("name", "Attraction"),
                        description=act.get("description"),
                        start_time=(act.get("start_time") or "")[:5] or None,
                        end_time=(act.get("end_time") or "")[:5] or None,
                        visit_duration_minutes=int(act.get("visit_duration_minutes", 60) or 60),
                        estimated_cost_paise=int(act.get("entry_fee_paise", 0) or 0),
                        cost_basis="per_group" if trip.traveler_count > 1 else "per_person",
                        transport_to_next_minutes=act.get("travel_time_to_next_minutes"),
                        is_important=bool(act.get("is_important", False)),
                        sequence_number=seq,
                    )
                )
                seq += 1

            for meal in day_payload.get("meal_breaks", []):
                self.db.add(
                    TripItem(
                        trip_day_id=t_day.id,
                        item_type="meal",
                        title=f"{str(meal.get('meal_type', 'meal')).title()}: {meal.get('suggestion', 'Local meal')}",
                        estimated_cost_paise=int(meal.get("estimated_cost_paise", 0) or 0),
                        cost_basis="per_group" if trip.traveler_count > 1 else "per_person",
                        sequence_number=seq,
                    )
                )
                seq += 1

    async def get_trip_by_id(self, trip_id: int) -> Optional[Trip]:
        stmt = (
            select(Trip)
            .where(Trip.id == trip_id)
            .options(
                selectinload(Trip.days).selectinload(TripDay.items),
                selectinload(Trip.expenses),
                selectinload(Trip.checklist_items),
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_trip_by_share_token(self, share_token: str) -> Optional[Trip]:
        stmt = (
            select(Trip)
            .where(Trip.share_token == share_token, Trip.is_shared.is_(True))
            .options(selectinload(Trip.days).selectinload(TripDay.items))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_trips(
        self,
        *,
        user_id: Optional[int] = None,
        guest_token: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Trip]:
        stmt = select(Trip).options(selectinload(Trip.days).selectinload(TripDay.items))
        if user_id is not None:
            stmt = stmt.where(Trip.user_id == user_id)
        elif guest_token is not None:
            stmt = stmt.where(Trip.user_id.is_(None), Trip.guest_token == guest_token)
        else:
            return []
        stmt = stmt.order_by(desc(Trip.created_at), desc(Trip.id)).offset(offset).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().unique().all())

    async def update_trip(
        self,
        trip: Trip,
        *,
        title: Optional[str] = None,
        pace: Optional[str] = None,
        traveler_count: Optional[int] = None,
        budget_amount_paise: Optional[int] = None,
        status: Optional[str] = None,
        itinerary_data: Optional[dict] = None,
        total_estimated_cost_paise: Optional[int] = None,
        bump_sync_version: bool = True,
    ) -> Trip:
        if title is not None:
            trip.title = title
        if pace is not None:
            trip.pace = pace
        if traveler_count is not None:
            trip.traveler_count = traveler_count
        if budget_amount_paise is not None:
            trip.budget_amount_paise = budget_amount_paise
        if status is not None:
            trip.status = status
        if total_estimated_cost_paise is not None:
            trip.total_estimated_cost_paise = total_estimated_cost_paise
        if itinerary_data is not None:
            trip.itinerary_data = itinerary_data
            trip.itinerary_version += 1
            # Replace normalized days & items atomically inside current transaction
            for existing_day in list(trip.days):
                await self.db.delete(existing_day)
            await self.db.flush()
            await self._sync_days_and_items(trip, itinerary_data)
        if bump_sync_version:
            trip.sync_version += 1
        await self.db.flush()
        return await self.get_trip_by_id(trip.id)  # type: ignore[return-value]

    async def delete_trip(self, trip: Trip) -> None:
        await self.db.delete(trip)
        await self.db.flush()

    async def enable_trip_sharing(self, trip: Trip) -> Trip:
        if not trip.share_token:
            trip.share_token = secrets.token_urlsafe(18)
        trip.is_shared = True
        await self.db.flush()
        return trip

    # ── Expenses ─────────────────────────────────────────────────────

    async def add_expense(
        self,
        *,
        trip_id: int,
        category: str,
        title: str,
        amount_paise: int,
        paid_by: str = "Self",
        split_among_count: int = 1,
        is_shared: bool = True,
        notes: Optional[str] = None,
    ) -> TripExpense:
        expense = TripExpense(
            trip_id=trip_id,
            category=category,
            title=title,
            amount_paise=amount_paise,
            paid_by=paid_by,
            split_among_count=max(1, split_among_count),
            is_shared=is_shared,
            notes=notes,
        )
        self.db.add(expense)
        await self.db.flush()
        return expense

    async def list_expenses(self, trip_id: int) -> List[TripExpense]:
        stmt = (
            select(TripExpense)
            .where(TripExpense.trip_id == trip_id)
            .order_by(desc(TripExpense.incurred_at), desc(TripExpense.id))
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def delete_expense(self, trip_id: int, expense_id: int) -> bool:
        stmt = select(TripExpense).where(
            TripExpense.id == expense_id,
            TripExpense.trip_id == trip_id,
        )
        exp = (await self.db.execute(stmt)).scalar_one_or_none()
        if not exp:
            return False
        await self.db.delete(exp)
        await self.db.flush()
        return True

    # ── Checklists ───────────────────────────────────────────────────

    async def add_checklist_item(
        self,
        *,
        trip_id: int,
        title: str,
        checklist_type: str = "packing",
        category: str = "general",
        is_checked: bool = False,
    ) -> TripChecklistItem:
        item = TripChecklistItem(
            trip_id=trip_id,
            checklist_type=checklist_type,
            title=title,
            category=category,
            is_checked=is_checked,
        )
        self.db.add(item)
        await self.db.flush()
        return item

    async def list_checklist_items(
        self,
        trip_id: int,
        checklist_type: Optional[str] = None,
    ) -> List[TripChecklistItem]:
        stmt = select(TripChecklistItem).where(TripChecklistItem.trip_id == trip_id)
        if checklist_type:
            stmt = stmt.where(TripChecklistItem.checklist_type == checklist_type)
        stmt = stmt.order_by(TripChecklistItem.id)
        return list((await self.db.execute(stmt)).scalars().all())

    async def toggle_checklist_item(
        self,
        trip_id: int,
        item_id: int,
        is_checked: bool,
    ) -> Optional[TripChecklistItem]:
        stmt = select(TripChecklistItem).where(
            TripChecklistItem.id == item_id,
            TripChecklistItem.trip_id == trip_id,
        )
        item = (await self.db.execute(stmt)).scalar_one_or_none()
        if not item:
            return None
        item.is_checked = is_checked
        await self.db.flush()
        return item

    async def delete_checklist_item(self, trip_id: int, item_id: int) -> bool:
        stmt = select(TripChecklistItem).where(
            TripChecklistItem.id == item_id,
            TripChecklistItem.trip_id == trip_id,
        )
        item = (await self.db.execute(stmt)).scalar_one_or_none()
        if not item:
            return False
        await self.db.delete(item)
        await self.db.flush()
        return True

    # ── Feedback & Booking Attribution ───────────────────────────────

    async def create_feedback(
        self,
        *,
        rating: int,
        feedback_reason: Optional[str] = None,
        trip_id: Optional[int] = None,
        item_id: Optional[int] = None,
        user_id: Optional[int] = None,
        actual_cost_paise: Optional[int] = None,
    ) -> Feedback:
        fb = Feedback(
            user_id=user_id,
            trip_id=trip_id,
            item_id=item_id,
            rating=rating,
            feedback_reason=feedback_reason,
            actual_cost_paise=actual_cost_paise,
        )
        self.db.add(fb)
        await self.db.flush()
        return fb

    async def create_booking_click(
        self,
        *,
        provider: str,
        destination_url: str,
        trip_id: Optional[int] = None,
        destination_id: Optional[int] = None,
        item_id: Optional[int] = None,
        user_id: Optional[int] = None,
        attribution_id: Optional[str] = None,
    ) -> BookingClick:
        click = BookingClick(
            user_id=user_id,
            trip_id=trip_id,
            destination_id=destination_id,
            item_id=item_id,
            provider=provider,
            destination_url=destination_url,
            attribution_id=attribution_id,
        )
        self.db.add(click)
        await self.db.flush()
        return click
