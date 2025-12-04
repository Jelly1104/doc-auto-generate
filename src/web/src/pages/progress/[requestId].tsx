import React, { useState, useEffect } from "react";
import { useRouter } from "next/router";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { DocGeneratorAPI, GenerationResponse, StageInfo } from "@/lib/api";
import {
  Loader2,
  CheckCircle,
  AlertCircle,
  ChevronDown,
  ChevronRight,
} from "lucide-react";
import ReactMarkdown from "react-markdown";

const api = new DocGeneratorAPI();

export default function ProgressPage() {
  const router = useRouter();
  const { requestId } = router.query;
  const [status, setStatus] = useState<GenerationResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [output, setOutput] = useState<Record<string, string> | null>(null);
  const [expandedStages, setExpandedStages] = useState<Record<string, boolean>>(
    {}
  );
  const [pollingInterval, setPollingInterval] = useState<number | null>(null);

  useEffect(() => {
    if (!requestId || typeof requestId !== "string") return;

    const fetchStatus = async () => {
      try {
        const data = await api.getGenerationStatus(requestId);
        setStatus(data);
        setError("");

        // 완료되면 결과 조회
        if (data.status === "completed") {
          try {
            const outputData = await api.getGenerationOutput(requestId);
            setOutput(outputData.documents);
          } catch (err) {
            console.error("결과 조회 실패:", err);
          }
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : "상태 조회 실패");
      } finally {
        setIsLoading(false);
      }
    };

    fetchStatus();

    // 진행 중이면 2초마다 업데이트
    if (status?.status === "in_progress" || isLoading) {
      const interval = setInterval(fetchStatus, 2000);
      setPollingInterval(interval as any);
      return () => clearInterval(interval);
    }
  }, [requestId, status?.status]);

  if (!requestId) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-primary-50 to-primary-100 p-4">
        <div className="container mx-auto text-center py-12">
          <p className="text-lg text-gray-600">로딩 중...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-primary-100">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8 flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              생성 진행상황
            </h1>
            <p className="text-gray-600">요청 ID: {requestId}</p>
          </div>
          <Link href="/">
            <Button variant="outline">← 돌아가기</Button>
          </Link>
        </div>

        {/* Error */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-8 flex gap-3">
            <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="font-semibold text-red-900">오류</h3>
              <p className="text-red-700">{error}</p>
            </div>
          </div>
        )}

        {/* Status Overview */}
        {status && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-sm font-medium text-gray-600 mb-2">상태</h3>
              <div className="flex items-center gap-2">
                {status.status === "in_progress" && (
                  <>
                    <Loader2 className="w-5 h-5 text-blue-600 animate-spin" />
                    <span className="text-lg font-semibold text-blue-600">
                      진행 중
                    </span>
                  </>
                )}
                {status.status === "completed" && (
                  <>
                    <CheckCircle className="w-5 h-5 text-green-600" />
                    <span className="text-lg font-semibold text-green-600">
                      완료
                    </span>
                  </>
                )}
                {status.status === "failed" && (
                  <>
                    <AlertCircle className="w-5 h-5 text-red-600" />
                    <span className="text-lg font-semibold text-red-600">
                      실패
                    </span>
                  </>
                )}
                {status.status === "pending" && (
                  <>
                    <Loader2 className="w-5 h-5 text-gray-400" />
                    <span className="text-lg font-semibold text-gray-600">
                      대기 중
                    </span>
                  </>
                )}
              </div>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-sm font-medium text-gray-600 mb-2">
                단계 진행률
              </h3>
              <p className="text-2xl font-bold text-primary-600">
                {status.stages.filter((s) => s.status === "completed").length}/
                {status.stages.length}
              </p>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-sm font-medium text-gray-600 mb-2">
                예상 토큰
              </h3>
              <p className="text-2xl font-bold text-gray-900">
                {status.stages
                  .reduce((sum, s) => sum + s.token_estimate, 0)
                  .toLocaleString()}
              </p>
            </div>
          </div>
        )}

        {/* Stages */}
        <div className="bg-white rounded-lg shadow">
          <div className="p-6 border-b">
            <h2 className="text-xl font-bold text-gray-900">생성 단계</h2>
          </div>

          {status?.stages && status.stages.length > 0 ? (
            <div className="divide-y">
              {status.stages.map((stage: StageInfo, index: number) => (
                <div key={stage.stage} className="p-6">
                  <button
                    onClick={() =>
                      setExpandedStages({
                        ...expandedStages,
                        [stage.stage]: !expandedStages[stage.stage],
                      })
                    }
                    className="w-full flex items-center justify-between hover:bg-gray-50 -m-6 p-6">
                    <div className="flex items-center gap-4 flex-1">
                      {expandedStages[stage.stage] ? (
                        <ChevronDown className="w-5 h-5 text-gray-400" />
                      ) : (
                        <ChevronRight className="w-5 h-5 text-gray-400" />
                      )}

                      <div>
                        {stage.status === "completed" && (
                          <CheckCircle className="w-6 h-6 text-green-600 inline mr-2" />
                        )}
                        {stage.status === "in_progress" && (
                          <Loader2 className="w-6 h-6 text-blue-600 inline mr-2 animate-spin" />
                        )}
                        {stage.status === "pending" && (
                          <div className="w-6 h-6 rounded-full border-2 border-gray-300 inline mr-2" />
                        )}
                        {stage.status === "failed" && (
                          <AlertCircle className="w-6 h-6 text-red-600 inline mr-2" />
                        )}

                        <div className="text-left">
                          <h3 className="font-semibold text-gray-900">
                            {stage.name}
                          </h3>
                          <p className="text-sm text-gray-500">
                            {stage.description}
                          </p>
                        </div>
                      </div>

                      <div className="text-right">
                        {stage.token_estimate > 0 && (
                          <div className="text-sm text-gray-600">
                            ~{stage.token_estimate.toLocaleString()} tokens
                          </div>
                        )}
                        <div
                          className={`text-sm font-medium ${
                            stage.status === "completed"
                              ? "text-green-600"
                              : stage.status === "in_progress"
                              ? "text-blue-600"
                              : stage.status === "failed"
                              ? "text-red-600"
                              : "text-gray-500"
                          }`}>
                          {stage.status === "completed" && "완료"}
                          {stage.status === "in_progress" && "진행 중"}
                          {stage.status === "pending" && "대기"}
                          {stage.status === "failed" && "실패"}
                        </div>
                      </div>
                    </div>
                  </button>

                  {expandedStages[stage.stage] && (
                    <div className="mt-4 pt-4 border-t">
                      {stage.error && (
                        <div className="bg-red-50 text-red-700 p-3 rounded text-sm mb-4">
                          {stage.error}
                        </div>
                      )}
                      {stage.output_path && (
                        <div className="text-sm text-gray-600">
                          <p className="font-medium mb-1">출력 경로:</p>
                          <code className="bg-gray-100 px-2 py-1 rounded block">
                            {stage.output_path}
                          </code>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <div className="p-6 text-center text-gray-600">
              {isLoading ? "로딩 중..." : "단계 정보가 없습니다."}
            </div>
          )}
        </div>

        {/* Generated Documents */}
        {output && Object.keys(output).length > 0 && (
          <div className="mt-8 bg-white rounded-lg shadow">
            <div className="p-6 border-b">
              <h2 className="text-xl font-bold text-gray-900">생성된 문서</h2>
            </div>

            <div className="divide-y">
              {Object.entries(output).map(([filename, content]) => (
                <details
                  key={filename}
                  className="p-6 hover:bg-gray-50 cursor-pointer">
                  <summary className="font-medium text-gray-900">
                    {filename}
                  </summary>
                  <div className="mt-4 prose prose-sm max-w-none">
                    <ReactMarkdown className="text-gray-700">
                      {content}
                    </ReactMarkdown>
                  </div>
                </details>
              ))}
            </div>
          </div>
        )}

        {/* Download Button */}
        {status?.status === "completed" && output && (
          <div className="mt-8 flex justify-center">
            <Button
              size="lg"
              className="bg-green-600 hover:bg-green-700"
              onClick={() => {
                const zip = require("jszip")();
                Object.entries(output).forEach(([filename, content]) => {
                  zip.file(filename, content);
                });
                zip.generateAsync({ type: "blob" }).then((blob: Blob) => {
                  const url = URL.createObjectURL(blob);
                  const a = document.createElement("a");
                  a.href = url;
                  a.download = `documents_${new Date().getTime()}.zip`;
                  a.click();
                  URL.revokeObjectURL(url);
                });
              }}>
              📦 모든 문서 다운로드
            </Button>
          </div>
        )}
      </div>
    </div>
  );
}
