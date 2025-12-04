import axios, { AxiosInstance } from "axios";

interface GenerationConfig {
  llm_provider: string;
  llm_model?: string;
  pipeline_mode: string;
  qa_iterations: number;
  until_stage?: string;
}

interface UserInputRequest {
  project_name: string;
  description: string;
  target_users: string;
  key_features: string[];
  business_goals: string;
  constraints?: string;
  additional_notes?: string;
}

interface GenerationRequest {
  user_input: UserInputRequest;
  config: GenerationConfig;
}

interface StageInfo {
  stage: string;
  name: string;
  description: string;
  status: string;
  output_path?: string;
  error?: string;
  token_estimate: number;
}

interface GenerationResponse {
  request_id: string;
  status: string;
  stages: StageInfo[];
  error?: string;
}

interface GenerationOutput {
  request_id: string;
  feature_name: string;
  documents: Record<string, string>;
}

class DocGeneratorAPI {
  private client: AxiosInstance;

  constructor(baseURL: string = "/api") {
    this.client = axios.create({
      baseURL,
      timeout: 30000,
      headers: {
        "Content-Type": "application/json",
      },
    });
  }

  async health() {
    const response = await this.client.get("/health");
    return response.data;
  }

  async getPipelines() {
    const response = await this.client.get("/pipelines");
    return response.data;
  }

  async generateDocuments(request: GenerationRequest) {
    const response = await this.client.post("/generate", request);
    return response.data as { request_id: string; status: string };
  }

  async getGenerationStatus(requestId: string) {
    const response = await this.client.get(`/generate/${requestId}/status`);
    return response.data as GenerationResponse;
  }

  async getGenerationOutput(requestId: string, stage?: string) {
    const params = stage ? { stage } : {};
    const response = await this.client.get(`/generate/${requestId}/output`, {
      params,
    });
    return response.data as GenerationOutput;
  }

  async cancelGeneration(requestId: string) {
    const response = await this.client.delete(`/generate/${requestId}`);
    return response.data;
  }
}

export { DocGeneratorAPI };
export type {
  GenerationConfig,
  UserInputRequest,
  GenerationRequest,
  StageInfo,
  GenerationResponse,
  GenerationOutput,
};
