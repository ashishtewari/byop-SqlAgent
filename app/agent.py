"""Agent setup: LLM, memory, and the classic LangChain agent executor.

Configures the SQL agent with OpenAI (gpt-4o-mini), conversation memory,
and a wrapper that fixes the 'multiple values for callbacks' issue when
using the classic OpenAIFunctions agent with the chat model. Exposes
agent_executor for use by the API and chat loop.
"""

import warnings
from langchain_core._api import LangChainDeprecationWarning
from langchain_classic.agents import initialize_agent, AgentType
from langchain_classic.memory import ConversationBufferMemory
from langchain_openai import ChatOpenAI
from langchain_core.runnables import ensure_config
from tools import tools

# Suppress deprecation warnings for classic agent + memory (migrate to LangGraph when ready)
warnings.filterwarnings("ignore", category=LangChainDeprecationWarning)


def _merge_callbacks_into_config(config, kwargs):
    """Move 'callbacks' from kwargs into config to avoid duplicate keyword in generate_prompt.

    The classic OpenAIFunctionsAgent calls llm.invoke(..., callbacks=callbacks), but
    BaseChatModel.invoke also passes callbacks=config.get('callbacks') to generate_prompt,
    causing TypeError. This pops callbacks from kwargs and sets them in config instead.

    Args:
        config: Optional runnable config dict (may be None).
        kwargs: Keyword arguments that may contain 'callbacks'.

    Returns:
        Tuple of (updated config dict, updated kwargs without 'callbacks').
    """
    callbacks = kwargs.pop("callbacks", None)
    if callbacks is not None:
        config = {**ensure_config(config), "callbacks": callbacks}
    return config, kwargs


class _LLMCallbacksInConfig(ChatOpenAI):
    """ChatOpenAI wrapper that passes callbacks only via config.

    Overrides invoke and ainvoke to merge any callbacks from kwargs into config
    before calling the parent, avoiding "multiple values for keyword argument
    'callbacks'" when used with the classic agent.
    """

    def invoke(self, input, config=None, **kwargs):
        """Invoke the model, ensuring callbacks are passed only in config."""
        config, kwargs = _merge_callbacks_into_config(config, kwargs)
        return super().invoke(input, config=config, **kwargs)

    async def ainvoke(self, input, config=None, **kwargs):
        """Async invoke the model, ensuring callbacks are passed only in config."""
        config, kwargs = _merge_callbacks_into_config(config, kwargs)
        return await super().ainvoke(input, config=config, **kwargs)


llm = _LLMCallbacksInConfig(model="gpt-4o-mini", streaming=True)

memory = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True
)

agent_executor = initialize_agent(
    tools=tools,
    llm=llm,
    agent=AgentType.OPENAI_FUNCTIONS,
    memory=memory,
    verbose=True,
)