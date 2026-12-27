from typing import Any

from agent import LoopData
from python.helpers.ember_boot import boot_prompt
from python.helpers.extension import Extension


class EmberBoot(Extension):
    async def execute(
        self,
        system_prompt: list[str] = [],
        loop_data: LoopData = LoopData(),
        **kwargs: Any,
    ):
        system_prompt.insert(0, boot_prompt())
