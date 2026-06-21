import { retrieveContext } from './utils';
import { BedrockAgentRuntimeClient } from "@aws-sdk/client-bedrock-agent-runtime";

jest.mock("@aws-sdk/client-bedrock-agent-runtime");

describe('retrieveContext', () => {
  it('should return empty context if knowledgeBaseId is missing', async () => {
    const result = await retrieveContext('query', '');
    expect(result.context).toBe('');
    expect(result.isRagWorking).toBe(false);
  });
});
