import { nextTick, ref } from 'vue';
import type { Ref } from 'vue';

export interface SmartChatMessage {
  id: number;
  role: 'user' | 'ai';
  content: string;
  pending?: boolean;
  streaming?: boolean;
}

interface SendSmartChatOptions {
  message: string;
  includeUserMessage: boolean;
  fallbackContent: string;
  errorFallbackContent?: string;
  createRequest: (params: {
    excludedMessageIds: number[];
    messages: SmartChatMessage[];
  }) => Promise<Response>;
  onStart?: () => void;
  onFinally?: () => void;
  onError?: () => void;
}

interface UseSmartChatResult {
  chatMessages: Ref<SmartChatMessage[]>;
  isStreaming: Ref<boolean>;
  chatStreamRef: Ref<HTMLDivElement | null>;
  sendMessage: (options: SendSmartChatOptions) => Promise<boolean>;
  scrollToBottomIfNearBottom: () => Promise<void>;
  resetMessages: (messages?: SmartChatMessage[]) => void;
}

export function useSmartChat(): UseSmartChatResult {
  const chatMessages = ref<SmartChatMessage[]>([]);
  const isStreaming = ref(false);
  const chatStreamRef = ref<HTMLDivElement | null>(null);
  let chatMessageId = 1;

  const scrollToBottomIfNearBottom = async () => {
    const container = chatStreamRef.value;
    if (!container) return;
    const isNearBottom = container.scrollHeight - container.scrollTop - container.clientHeight < 50;
    await nextTick();
    if (isNearBottom) {
      container.scrollTo({ top: container.scrollHeight, behavior: 'auto' });
    }
  };

  const finalizeStreamingMessage = (messageId: number, fallbackContent: string) => {
    const targetMessage = chatMessages.value.find((item) => item.id === messageId);
    if (!targetMessage) return;
    targetMessage.pending = false;
    targetMessage.streaming = false;
    targetMessage.content = targetMessage.content.trim() || fallbackContent;
  };

  const appendStreamChunkToMessage = (messageId: number, chunk: string) => {
    const safeChunk = String(chunk || '');
    if (!safeChunk) return;
    const targetMessage = chatMessages.value.find((item) => item.id === messageId);
    if (!targetMessage) return;
    targetMessage.content += safeChunk;
  };

  const consumeChatStream = async (response: Response, pendingId: number) => {
    if (!response.body) throw new Error('响应流为空');
    const reader = response.body.getReader();
    const decoder = new TextDecoder('utf-8');
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() ?? '';

      for (const rawLine of lines) {
        const line = rawLine.trim();
        if (!line || !line.startsWith('data: ')) continue;
        const payload = line.slice(6);
        if (!payload || payload === '[DONE]') continue;

        try {
          const parsed = JSON.parse(payload) as { chunk?: unknown };
          appendStreamChunkToMessage(pendingId, typeof parsed.chunk === 'string' ? parsed.chunk : '');
          await scrollToBottomIfNearBottom();
        } catch {
          // 忽略流式脏数据块
        }
      }
    }

    const tail = buffer.trim();
    if (!tail.startsWith('data: ')) return;
    const payload = tail.slice(6);
    if (!payload || payload === '[DONE]') return;

    try {
      const parsed = JSON.parse(payload) as { chunk?: unknown };
      appendStreamChunkToMessage(pendingId, typeof parsed.chunk === 'string' ? parsed.chunk : '');
      await scrollToBottomIfNearBottom();
    } catch {
      // 忽略流式尾包脏数据
    }
  };

  const resetMessages = (messages: SmartChatMessage[] = []) => {
    chatMessages.value = messages;
  };

  const sendMessage = async ({
    message,
    includeUserMessage,
    fallbackContent,
    errorFallbackContent,
    createRequest,
    onStart,
    onFinally,
    onError
  }: SendSmartChatOptions): Promise<boolean> => {
    const normalizedMessage = String(message || '').trim();
    if (!normalizedMessage || isStreaming.value) return false;

    const excludedMessageIds: number[] = [];

    if (includeUserMessage) {
      const userMessageId = chatMessageId++;
      excludedMessageIds.push(userMessageId);
      chatMessages.value.push({ id: userMessageId, role: 'user', content: normalizedMessage });
    }

    const pendingId = chatMessageId++;
    chatMessages.value.push({
      id: pendingId,
      role: 'ai',
      content: '',
      pending: true,
      streaming: true
    });

    isStreaming.value = true;
    onStart?.();
    await scrollToBottomIfNearBottom();

    try {
      const response = await createRequest({
        excludedMessageIds,
        messages: chatMessages.value
      });

      if (!response.ok) throw new Error('HTTP 请求失败');
      await consumeChatStream(response, pendingId);
      finalizeStreamingMessage(pendingId, fallbackContent);
      return true;
    } catch {
      finalizeStreamingMessage(pendingId, errorFallbackContent || fallbackContent);
      onError?.();
      return false;
    } finally {
      isStreaming.value = false;
      onFinally?.();
      await scrollToBottomIfNearBottom();
    }
  };

  return {
    chatMessages,
    isStreaming,
    chatStreamRef,
    sendMessage,
    scrollToBottomIfNearBottom,
    resetMessages
  };
}
