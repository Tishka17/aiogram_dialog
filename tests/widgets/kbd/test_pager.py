import pytest

from aiogram_dialog.widgets.kbd import (
    CurrentPage,
    FirstPage,
    LastPage,
    NextPage,
    PrevPage,
    StubScroll,
)


@pytest.mark.asyncio
async def test_pager_buttons_target_page_zero_when_no_pages(mock_manager):
    scroll = StubScroll(id="scroll", pages=0)
    for button in (
        NextPage(scroll=scroll, id="next"),
        CurrentPage(scroll=scroll, id="current"),
    ):
        res = await button.render_keyboard(data={}, manager=mock_manager)
        assert res[0][0].callback_data.endswith(":0")


@pytest.mark.asyncio
async def test_current_page_clamps_negative_saved_page(mock_manager):
    scroll = StubScroll(id="scroll", pages=3)
    await scroll.managed(mock_manager).set_page(-1)
    button = CurrentPage(scroll=scroll, id="current")
    res = await button.render_keyboard(data={}, manager=mock_manager)
    assert res[0][0].callback_data.endswith(":0")


@pytest.mark.asyncio
@pytest.mark.parametrize("saved_page", [3, -1])
async def test_pager_buttons_ignore_saved_page_when_no_pages(
        mock_manager, saved_page,
):
    scroll = StubScroll(id="scroll", pages=0)
    await scroll.managed(mock_manager).set_page(saved_page)
    for button in (
        FirstPage(scroll=scroll, id="first"),
        PrevPage(scroll=scroll, id="prev"),
        CurrentPage(scroll=scroll, id="current"),
        NextPage(scroll=scroll, id="next"),
        LastPage(scroll=scroll, id="last"),
    ):
        res = await button.render_keyboard(data={}, manager=mock_manager)
        assert res[0][0].callback_data.endswith(":0")
