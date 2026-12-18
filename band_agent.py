"""Connects RecallOps to a Band room. Run: python band_agent.py
In Band, add this agent to a room and message it with an alert."""
import asyncio
import os
import re

from dotenv import load_dotenv

load_dotenv()
import logging
logging.basicConfig(level=logging.INFO)
from band import Agent  # noqa: E402
from band.core.simple_adapter import SimpleAdapter  # noqa: E402

import agent as recallops  # noqa: E402


class RecallOpsAdapter(SimpleAdapter):
    async def on_message(self, msg, tools, history, participants_msg, contacts_msg,
                         *, is_session_bootstrap, room_id):
        alert = re.sub(r"@\S+", "", msg.content).strip()  # drop the @mention
        if not alert:
            await tools.send_message("Send me an alert and I'll check my memory.",
                                     mentions=[msg.sender_id])
            return
        try:
            # The triage call is blocking, so run it off the event loop.
            answer, used = await asyncio.to_thread(recallops.triage, alert, True)
            reply = f"{answer}\n\n(Hindsight memories used: {len(used)})"
        except Exception as e:
            reply = f"Sorry, triage failed: {e}"
        await tools.send_message(reply, mentions=[msg.sender_id])


async def main():
    bot = Agent.create(adapter=RecallOpsAdapter(),
                       agent_id=os.environ["BAND_AGENT_ID"],
                       api_key=os.environ["BAND_API_KEY"])
    await bot.run()


if __name__ == "__main__":
    asyncio.run(main())
