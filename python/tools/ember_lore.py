from python.helpers.ember_boot import pull
from python.helpers.tool import Response, Tool


class EmberLore(Tool):
    async def execute(self, **kwargs):
        source = self.args.get("source", "")
        query = self.args.get("query", "")
        conversation = self.args.get("conversation", "")
        return Response(
            message=pull(source=source, query=query, conversation=conversation),
            break_loop=False,
        )
