import React, { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { DocGeneratorAPI } from "@/lib/api";
import { FileText, Loader2, CheckCircle, AlertCircle } from "lucide-react";
import Link from "next/link";

const api = new DocGeneratorAPI();

export default function Home() {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);
  const [requestId, setRequestId] = useState("");

  const [formData, setFormData] = useState({
    project_name: "",
    description: "",
    target_users: "",
    key_features: [""],
    business_goals: "",
    constraints: "",
    additional_notes: "",
  });

  const [config, setConfig] = useState({
    llm_provider: "openai",
    llm_model: undefined,
    pipeline_mode: "full",
    qa_iterations: 2,
    until_stage: undefined,
  });

  const handleFeatureChange = (index: number, value: string) => {
    const newFeatures = [...formData.key_features];
    newFeatures[index] = value;
    setFormData({ ...formData, key_features: newFeatures });
  };

  const addFeature = () => {
    setFormData({
      ...formData,
      key_features: [...formData.key_features, ""],
    });
  };

  const removeFeature = (index: number) => {
    setFormData({
      ...formData,
      key_features: formData.key_features.filter((_, i) => i !== index),
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError("");
    setSuccess(false);

    try {
      const filteredFeatures = formData.key_features.filter((f) => f.trim());

      const result = await api.generateDocuments({
        user_input: {
          project_name: formData.project_name,
          description: formData.description,
          target_users: formData.target_users,
          key_features: filteredFeatures,
          business_goals: formData.business_goals,
          constraints: formData.constraints,
          additional_notes: formData.additional_notes,
        },
        config: config as any,
      });

      setRequestId(result.request_id);
      setSuccess(true);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "문서 생성 중 오류가 발생했습니다."
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-primary-100">
      <div className="container mx-auto px-4 py-12">
        {/* Header */}
        <div className="mb-12 text-center">
          <div className="flex items-center justify-center gap-3 mb-4">
            <FileText className="w-10 h-10 text-primary-600" />
            <h1 className="text-4xl font-bold text-gray-900">
              Doc Generator v0.3
            </h1>
          </div>
          <p className="text-lg text-gray-600">
            AI를 활용한 자동 문서 생성 플랫폼
          </p>
        </div>

        {success && requestId ? (
          <div className="max-w-2xl mx-auto">
            <div className="bg-green-50 border border-green-200 rounded-lg p-8 text-center">
              <CheckCircle className="w-12 h-12 text-green-600 mx-auto mb-4" />
              <h2 className="text-2xl font-bold text-green-900 mb-2">
                문서 생성이 시작되었습니다!
              </h2>
              <p className="text-green-700 mb-6">
                생성 과정을 모니터링하시려면 아래 버튼을 클릭해주세요.
              </p>
              <Link href={`/progress/${requestId}`}>
                <Button size="lg" className="bg-green-600 hover:bg-green-700">
                  생성 진행상황 보기
                </Button>
              </Link>
            </div>
          </div>
        ) : (
          <div className="max-w-4xl mx-auto">
            <div className="bg-white rounded-lg shadow-lg p-8">
              <form onSubmit={handleSubmit} className="space-y-8">
                {/* Error Alert */}
                {error && (
                  <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex gap-3">
                    <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
                    <div>
                      <h3 className="font-semibold text-red-900">오류</h3>
                      <p className="text-red-700">{error}</p>
                    </div>
                  </div>
                )}

                {/* Basic Info Section */}
                <div>
                  <h2 className="text-2xl font-bold text-gray-900 mb-6">
                    기본 정보
                  </h2>
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        프로젝트명 *
                      </label>
                      <Input
                        type="text"
                        placeholder="예: 피트니스 앱, 전자상거래 플랫폼"
                        required
                        value={formData.project_name}
                        onChange={(e) =>
                          setFormData({
                            ...formData,
                            project_name: e.target.value,
                          })
                        }
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        프로젝트 설명 *
                      </label>
                      <Textarea
                        placeholder="프로젝트의 전체적인 개요와 목표를 설명해주세요"
                        required
                        rows={4}
                        value={formData.description}
                        onChange={(e) =>
                          setFormData({
                            ...formData,
                            description: e.target.value,
                          })
                        }
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        타깃 사용자 *
                      </label>
                      <Input
                        type="text"
                        placeholder="예: 25-40세 직장인, 운동 관심층"
                        required
                        value={formData.target_users}
                        onChange={(e) =>
                          setFormData({
                            ...formData,
                            target_users: e.target.value,
                          })
                        }
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        비즈니스 목표 *
                      </label>
                      <Input
                        type="text"
                        placeholder="예: 월 1000명 신규 사용자 확보"
                        required
                        value={formData.business_goals}
                        onChange={(e) =>
                          setFormData({
                            ...formData,
                            business_goals: e.target.value,
                          })
                        }
                      />
                    </div>
                  </div>
                </div>

                {/* Features Section */}
                <div>
                  <h2 className="text-2xl font-bold text-gray-900 mb-6">
                    주요 기능
                  </h2>
                  <div className="space-y-3 mb-4">
                    {formData.key_features.map((feature, index) => (
                      <div key={index} className="flex gap-3">
                        <Input
                          type="text"
                          placeholder={`기능 ${index + 1}`}
                          value={feature}
                          onChange={(e) =>
                            handleFeatureChange(index, e.target.value)
                          }
                        />
                        {formData.key_features.length > 1 && (
                          <Button
                            type="button"
                            variant="destructive"
                            onClick={() => removeFeature(index)}
                            className="px-4">
                            제거
                          </Button>
                        )}
                      </div>
                    ))}
                  </div>
                  <Button
                    type="button"
                    variant="outline"
                    onClick={addFeature}
                    className="w-full">
                    + 기능 추가
                  </Button>
                </div>

                {/* Optional Info Section */}
                <div>
                  <h2 className="text-2xl font-bold text-gray-900 mb-6">
                    추가 정보 (선택)
                  </h2>
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        제약사항
                      </label>
                      <Textarea
                        placeholder="기술적, 비용적, 시간적 제약사항이 있다면 입력해주세요"
                        rows={3}
                        value={formData.constraints}
                        onChange={(e) =>
                          setFormData({
                            ...formData,
                            constraints: e.target.value,
                          })
                        }
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        추가 사항
                      </label>
                      <Textarea
                        placeholder="기타 참고 사항들을 입력해주세요"
                        rows={3}
                        value={formData.additional_notes}
                        onChange={(e) =>
                          setFormData({
                            ...formData,
                            additional_notes: e.target.value,
                          })
                        }
                      />
                    </div>
                  </div>
                </div>

                {/* Config Section */}
                <div>
                  <h2 className="text-2xl font-bold text-gray-900 mb-6">
                    생성 설정
                  </h2>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        LLM 제공자
                      </label>
                      <select
                        value={config.llm_provider}
                        onChange={(e) =>
                          setConfig({
                            ...config,
                            llm_provider: e.target.value,
                          })
                        }
                        className="w-full h-10 px-3 rounded-md border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-primary-500">
                        <option value="openai">OpenAI</option>
                        <option value="gemini">Gemini</option>
                        <option value="claude">Claude</option>
                      </select>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        파이프라인 모드
                      </label>
                      <select
                        value={config.pipeline_mode}
                        onChange={(e) =>
                          setConfig({
                            ...config,
                            pipeline_mode: e.target.value,
                          })
                        }
                        className="w-full h-10 px-3 rounded-md border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-primary-500">
                        <option value="full">Full (9단계)</option>
                        <option value="compact">Compact (4단계)</option>
                      </select>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        QA 반복 횟수
                      </label>
                      <Input
                        type="number"
                        min="0"
                        max="5"
                        value={config.qa_iterations}
                        onChange={(e) =>
                          setConfig({
                            ...config,
                            qa_iterations: parseInt(e.target.value),
                          })
                        }
                      />
                    </div>
                  </div>
                </div>

                {/* Submit Button */}
                <Button
                  type="submit"
                  size="lg"
                  disabled={isLoading}
                  className="w-full bg-primary-600 hover:bg-primary-700 text-white font-semibold">
                  {isLoading ? (
                    <>
                      <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                      생성 중...
                    </>
                  ) : (
                    "문서 생성 시작"
                  )}
                </Button>
              </form>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
