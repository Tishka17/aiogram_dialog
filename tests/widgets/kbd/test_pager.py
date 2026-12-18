import pytest

from aiogram_dialog.widgets.kbd import CurrentPage, NextPage, StubScroll


@pytest.mark.asyncio
async def test_pager_buttons_target_page_zero_when_no_pages(mock_manager):
    scroll = StubScroll(id="scroll", pages=0)
    for button in (
        NextPage(scroll=scroll, id="next"),
        CurrentPage(scroll=scroll, id="current"),
    ):
        res = await button.render_keyboard(data={}, manager=mock_manager)
        assert res[0][0].callback_data.endswith(":0")
