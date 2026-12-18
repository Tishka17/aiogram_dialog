from datetime import date

import pytest

from aiogram_dialog.widgets.kbd import (
    Calendar,
    CalendarConfig,
    CalendarScope,
)


@pytest.mark.asyncio
async def test_render_calendar(mock_manager):
    calendar = Calendar(id="calendar")
    res_days = await calendar.render_keyboard(data={}, manager=mock_manager)
    assert res_days
    calendar.set_scope(CalendarScope.MONTHS, mock_manager)
    res_months = await calendar.render_keyboard(data={}, manager=mock_manager)
    assert res_months
    assert res_months != res_days
    calendar.set_scope(CalendarScope.YEARS, mock_manager)
    res_years = await calendar.render_keyboard(data={}, manager=mock_manager)
    assert res_years
    assert res_years != res_days
    assert res_years != res_months

@pytest.mark.asyncio
async def test_month_pager_shown_in_max_year(mock_manager):
    calendar = Calendar(
        id="calendar",
        config=CalendarConfig(
            min_date=date(2020, 1, 1),
            max_date=date(2026, 12, 31),
        ),
    )
    calendar.set_scope(CalendarScope.MONTHS, mock_manager)
    calendar.set_offset(date(2026, 6, 1), mock_manager)
    res = await calendar.render_keyboard(data={}, manager=mock_manager)
    # Last row is the pager: previous year, zoom out, empty next button
    assert len(res[-1]) == 3
