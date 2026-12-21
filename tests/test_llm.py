import asyncio
import os
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, MagicMock, patch

import anthropic
import openai

from anthropic_client import AnthropicClient
from config import Settings
from llm_fabric import AsyncLLMManager
from mock_client import MockClient
from openai_client import OpenAIClient
from schemas import ChatMessage, ModelConfig, ModelResponse


async def chunks(*values):
    for value in values:
        if isinstance(value, BaseException):
            raise value
        yield value


def stream_context(iterator):
    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=iterator)
    context.__aexit__ = AsyncMock(return_value=False)
    return context


@contextmanager
def sdk_manager(provider):
    target = ('openai_client.AsyncOpenAI' if provider == 'openai'
              else 'anthropic_client.AsyncAnthropic')
    with patch.dict(os.environ, {
        'LLM_PROVIDER': provider,
        'OPENAI_API_KEY': 'test-openai',
        'ANTHROPIC_API_KEY': 'test-anthropic',
    }, clear=True), patch(target) as sdk:
        manager = AsyncLLMManager(Settings(_env_file=None))
        yield manager, sdk


class SDKTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.messages = [ChatMessage(role='system', content='Tutor'),
                         ChatMessage(role='user', content='Hola')]
        self.params = ModelConfig(max_tokens=40)

    async def test_generate_and_switch_provider_from_environment(self):
        for provider, client_class in [('openai', OpenAIClient),
                                       ('anthropic', AnthropicClient)]:
            with self.subTest(provider=provider), sdk_manager(provider) as (manager, sdk):
                self.assertIsInstance(manager.client, client_class)
                api = sdk.return_value
                create = AsyncMock(return_value=(
                    NS(choices=[NS(message=NS(content='Hola'))]) if provider == 'openai'
                    else NS(content=[NS(text='Hola')])
                ))
                if provider == 'openai':
                    api.chat.completions.create = create
                else:
                    api.messages.create = create
                result = await manager.generate(self.messages, self.params)
                self.assertEqual(result, ModelResponse(provider=provider, content='Hola'))
                kwargs = create.await_args.kwargs
                self.assertEqual(kwargs['model'], getattr(manager.settings, provider + '_model'))
                if provider == 'openai':
                    self.assertEqual(kwargs['max_completion_tokens'], 40)
                    self.assertEqual(kwargs['messages'][0]['role'], 'system')
                else:
                    self.assertEqual(kwargs['max_tokens'], 40)
                    self.assertEqual(kwargs['system'], 'Tutor')
                    self.assertEqual(kwargs['messages'], [{'role': 'user', 'content': 'Hola'}])
                self.assertEqual(sdk.call_args.kwargs['max_retries'], 0)

    async def test_stream_both_sdks_and_close_resources(self):
        for provider in ['openai', 'anthropic']:
            with self.subTest(provider=provider), sdk_manager(provider) as (manager, sdk):
                if provider == 'openai':
                    context = stream_context(chunks(
                        NS(choices=[]), NS(choices=[NS(delta=NS(content=None))]),
                        NS(choices=[NS(delta=NS(content='Ho'))]),
                        NS(choices=[NS(delta=NS(content='la'))]),
                    ))
                    sdk.return_value.chat.completions.create = AsyncMock(return_value=context)
                else:
                    context = stream_context(NS(text_stream=chunks('Ho', 'la')))
                    sdk.return_value.messages.stream.return_value = context
                self.assertEqual([part async for part in manager.stream(self.messages, self.params)], ['Ho', 'la'])
                context.__aexit__.assert_awaited_once()

    async def test_sdk_connection_errors_retry_for_both_modes(self):
        for provider, module in [('openai', openai), ('anthropic', anthropic)]:
            for mode in ['generate', 'stream']:
                with self.subTest(provider=provider, mode=mode), sdk_manager(provider) as (manager, sdk), patch('llm_fabric.asyncio.sleep', new_callable=AsyncMock) as sleep:
                    error = module.APIConnectionError(request=MagicMock())
                    if provider == 'openai':
                        success = (NS(choices=[NS(message=NS(content='ok'))]) if mode == 'generate'
                                   else stream_context(chunks(NS(choices=[NS(delta=NS(content='ok'))]))))
                        create = AsyncMock(side_effect=[error, success])
                        sdk.return_value.chat.completions.create = create
                    elif mode == 'generate':
                        create = AsyncMock(side_effect=[error, NS(content=[NS(text='ok')])])
                        sdk.return_value.messages.create = create
                    else:
                        create = MagicMock(side_effect=[error, stream_context(NS(text_stream=chunks('ok')))])
                        sdk.return_value.messages.stream = create
                    if mode == 'generate':
                        self.assertEqual((await manager.generate(self.messages, self.params)).content, 'ok')
                    else:
                        self.assertEqual([part async for part in manager.stream(self.messages, self.params)], ['ok'])
                    self.assertEqual(create.call_count, 2)
                    sleep.assert_awaited_once_with(2)

    async def test_rate_limit_retry_both_sdks(self):
        for provider, module in [('openai', openai), ('anthropic', anthropic)]:
            for mode in ['generate', 'stream']:
                with self.subTest(provider=provider, mode=mode), sdk_manager(provider) as (manager, sdk), patch('llm_fabric.asyncio.sleep', new_callable=AsyncMock) as sleep:
                    response = MagicMock(status_code=429)
                    error = module.RateLimitError('limited', response=response, body=None)
                    if mode == 'generate':
                        manager.client.generate = AsyncMock(side_effect=[error, ModelResponse(provider=provider, content='ok')])
                        self.assertEqual((await manager.generate(self.messages, self.params)).content, 'ok')
                    else:
                        manager.client.stream = MagicMock(side_effect=[chunks(error), chunks('ok')])
                        self.assertEqual([p async for p in manager.stream(self.messages, self.params)], ['ok'])
                    sleep.assert_awaited_once_with(2)


class PolicyTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.manager = AsyncLLMManager(Settings(_env_file=None, llm_provider='mock'))
        self.messages = [ChatMessage(role='user', content='Hola')]
        self.params = ModelConfig()

    async def test_mock_without_env_or_credentials(self):
        with patch.dict(os.environ, {}, clear=True):
            manager = AsyncLLMManager(Settings(_env_file=None))
        self.assertIsInstance(manager.client, MockClient)
        response = await manager.generate(self.messages, self.params)
        stream = ''.join([p async for p in manager.stream(self.messages, self.params)])
        self.assertEqual(response.provider, 'mock')
        self.assertEqual(response.content, stream)

    async def test_main_runs_offline_without_env(self):
        import main
        with patch.dict(os.environ, {}, clear=True), patch(
            'llm_fabric.Settings', side_effect=lambda: Settings(_env_file=None)
        ), patch('builtins.print') as output, patch(
            'openai_client.AsyncOpenAI', side_effect=AssertionError('Unexpected SDK')
        ), patch('anthropic_client.AsyncAnthropic', side_effect=AssertionError('Unexpected SDK')):
            await main.main()
        printed = ' '.join(str(call.args[0]) for call in output.call_args_list if call.args)
        self.assertIn('[mock]', printed)
        self.assertIn('Modo streaming', printed)

    async def test_retry_exhaustion_and_backoff_both_modes(self):
        for mode in ['generate', 'stream']:
            with self.subTest(mode=mode), patch('llm_fabric.asyncio.sleep', new_callable=AsyncMock) as sleep:
                error = TimeoutError('expired')
                operation = (AsyncMock(side_effect=error) if mode == 'generate'
                             else MagicMock(side_effect=lambda *args: chunks(error)))
                setattr(self.manager.client, mode, operation)
                with self.assertRaises(TimeoutError):
                    if mode == 'generate':
                        await self.manager.generate(self.messages, self.params)
                    else:
                        _ = [p async for p in self.manager.stream(self.messages, self.params)]
                self.assertEqual(operation.call_count, 3)
                self.assertEqual([call.args[0] for call in sleep.await_args_list], [2, 4])

    async def test_real_timeout_and_cleanup_both_modes(self):
        for mode in ['generate', 'stream']:
            with self.subTest(mode=mode), patch('llm_fabric.asyncio.sleep', new_callable=AsyncMock) as sleep:
                manager = AsyncLLMManager(Settings(_env_file=None, llm_provider='mock'), timeout=0.01, intentos=2)
                closed = []
                async def hang(*args):
                    try:
                        await asyncio.Event().wait()
                    finally:
                        closed.append(True)
                async def hanging_stream(*args):
                    await hang()
                    yield 'unreachable'
                operation = AsyncMock(side_effect=hang) if mode == 'generate' else MagicMock(side_effect=hanging_stream)
                setattr(manager.client, mode, operation)
                with self.assertRaises(TimeoutError):
                    if mode == 'generate':
                        await manager.generate(self.messages, self.params)
                    else:
                        _ = [p async for p in manager.stream(self.messages, self.params)]
                self.assertEqual(operation.call_count, 2)
                self.assertEqual(len(closed), 2)
                sleep.assert_awaited_once_with(2)

    async def test_permanent_sdk_errors_do_not_retry(self):
        for module in [openai, anthropic]:
            for mode in ['generate', 'stream']:
                with self.subTest(sdk=module.__name__, mode=mode), patch('llm_fabric.asyncio.sleep', new_callable=AsyncMock) as sleep:
                    error = module.AuthenticationError('invalid', response=MagicMock(status_code=401), body=None)
                    operation = AsyncMock(side_effect=error) if mode == 'generate' else MagicMock(side_effect=lambda *args: chunks(error))
                    setattr(self.manager.client, mode, operation)
                    with self.assertRaises(module.AuthenticationError):
                        if mode == 'generate':
                            await self.manager.generate(self.messages, self.params)
                        else:
                            _ = [p async for p in self.manager.stream(self.messages, self.params)]
                    self.assertEqual(operation.call_count, 1)
                    sleep.assert_not_awaited()

    async def test_partial_stream_restarts_after_failure(self):
        self.manager.client.stream = MagicMock(side_effect=[chunks('partial', TimeoutError()), chunks('new', ' answer')])
        with patch('llm_fabric.asyncio.sleep', new_callable=AsyncMock):
            result = [p async for p in self.manager.stream(self.messages, self.params)]
        self.assertEqual(result, ['partial', 'new', ' answer'])

    async def test_cancellation_is_not_retried(self):
        self.manager.client.generate = AsyncMock(side_effect=asyncio.CancelledError())
        with patch('llm_fabric.asyncio.sleep', new_callable=AsyncMock) as sleep:
            with self.assertRaises(asyncio.CancelledError):
                await self.manager.generate(self.messages, self.params)
            sleep.assert_not_awaited()

    def test_invalid_provider_and_missing_keys(self):
        with patch.dict(os.environ, {}, clear=True):
            for provider in ['openai', 'anthropic', 'unknown']:
                with self.subTest(provider=provider), self.assertRaises(ValueError):
                    AsyncLLMManager(Settings(_env_file=None, llm_provider=provider))

    def test_invalid_retry_settings(self):
        for kwargs in [{'intentos': 0}, {'timeout': 0}]:
            with self.assertRaises(ValueError):
                AsyncLLMManager(**kwargs)

    def test_requirements_is_utf8_without_bom(self):
        raw = Path('requirements.txt').read_bytes()
        self.assertFalse(raw.startswith((b'\xff\xfe', b'\xfe\xff', b'\xef\xbb\xbf')))
        self.assertNotIn('\x00', raw.decode('utf-8'))


if __name__ == '__main__':
    unittest.main()
