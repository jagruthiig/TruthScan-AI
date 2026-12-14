import { useState, useEffect } from "react";
import { Upload, Brain, RefreshCw } from "lucide-react";

export default function App() {
  const [uploadedImage, setUploadedImage] = useState<string | null>(null);

  const [prediction, setPrediction] = useState<string | null>(null);
  const [confidence, setConfidence] = useState<number | null>(null);
  const [rawScore, setRawScore] = useState<number | null>(null);

  const [isProcessing, setIsProcessing] = useState(false);
  const [scanLine, setScanLine] = useState(0);

  useEffect(() => {
    let interval: ReturnType<typeof setInterval> | undefined;

    if (isProcessing) {
      interval = setInterval(() => {
        setScanLine((prev) => (prev >= 100 ? 0 : prev + 2));
      }, 20);
    }

    return () => clearInterval(interval);
  }, [isProcessing]);

  const handleImageUpload = (
    e: React.ChangeEvent<HTMLInputElement>
  ) => {
    const file = e.target.files?.[0];

    if (!file) return;

    const reader = new FileReader();

    reader.onload = (event) => {
      setUploadedImage(event.target?.result as string);

      setPrediction(null);
      setConfidence(null);
      setRawScore(null);
    };

    reader.readAsDataURL(file);
  };

  const handleAnalyzeImage = async () => {
    if (!uploadedImage) return;

    setIsProcessing(true);

    try {
      const blob = await fetch(uploadedImage).then((res) =>
        res.blob()
      );

      const file = new File([blob], "image.jpg");

      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(
        `${import.meta.env.VITE_API_URL}/predict`,
        {
          method: "POST",
          body: formData,
        }
      );

      if (!response.ok) {
        throw new Error(
          `Server Error: ${response.status}`
        );
      }

      const data = await response.json();

      console.log("API Response:", data);

      setPrediction(data.prediction);
      setConfidence(data.confidence);
      setRawScore(data.raw_score);

    } catch (err: unknown) {
      console.error(err);
      alert(
        err instanceof Error
          ? err.message
          : "Prediction Failed"
      );
    } finally {
      setIsProcessing(false);
    }
  };

  const handleReset = () => {
    setUploadedImage(null);
    setPrediction(null);
    setConfidence(null);
    setRawScore(null);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 py-12 px-4">

      <div className="max-w-4xl mx-auto">

        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold bg-gradient-to-r from-purple-600 to-blue-600 bg-clip-text text-transparent mb-4">
            TruthScan AI
          </h1>

          <p className="text-xl text-slate-600">
            DeepFake Image Detector
          </p>
        </div>

        <div className="bg-white rounded-2xl shadow-xl p-8 space-y-8">

          <div>
            <label className="block text-lg font-semibold text-slate-700 mb-4">
              Upload Any Image
            </label>

            <div className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center">

              <input
                type="file"
                accept="image/png,image/jpeg,image/jpg"
                onChange={handleImageUpload}
                className="hidden"
                id="image-upload"
              />

              <label
                htmlFor="image-upload"
                className="cursor-pointer"
              >

                {uploadedImage ? (

                  <div className="relative inline-block">

                    <img
                      src={uploadedImage}
                      alt="Uploaded"
                      className="max-h-64 mx-auto rounded-lg"
                    />

                    {isProcessing && (
                      <>
                        <div
                          className="absolute left-0 w-full h-1 bg-green-400"
                          style={{
                            top: `${scanLine}%`,
                            transition: "top 0.02s linear",
                          }}
                        />

                        <div className="absolute inset-0 bg-green-500/10 rounded-lg" />
                      </>
                    )}

                  </div>

                ) : (

                  <div className="flex flex-col items-center gap-3">
                    <Upload className="w-12 h-12 text-slate-400" />

                    <p className="text-slate-600">
                      Click to Upload JPG or PNG
                    </p>
                  </div>

                )}

              </label>

            </div>

          </div>

          <button
            onClick={handleAnalyzeImage}
            disabled={!uploadedImage || isProcessing}
            className="w-full bg-gradient-to-r from-purple-600 to-blue-600 text-white py-4 rounded-xl font-semibold text-lg flex items-center justify-center gap-3"
          >
            <Brain className="w-6 h-6" />

            {isProcessing
              ? "Scanning image with AI..."
              : "Analyze Image"}
          </button>

          {prediction && (

            <div className="bg-gradient-to-r from-purple-50 to-blue-50 rounded-xl p-6 text-center">

              <h2 className="text-2xl font-bold text-slate-700 mb-4">
                Prediction Result
              </h2>

              <p
                className="text-4xl font-bold"
                style={{
                  color:
                    prediction === "REAL"
                      ? "#10b981"
                      : "#ef4444",
                }}
              >
                {prediction}
              </p>

              <div className="mt-6 space-y-2">

                <p className="text-lg text-slate-700">
                  Confidence: {confidence}%
                </p>

                <p className="text-lg text-slate-700">
                  Real Probability:{" "}
                  {rawScore !== null
                    ? (rawScore * 100).toFixed(2)
                    : 0}
                  %
                </p>

                <p className="text-sm text-slate-500">
                  Fake Probability:{" "}
                  {rawScore !== null
                    ? ((1 - rawScore) * 100).toFixed(2)
                    : 0}
                  %
                </p>

              </div>

            </div>

          )}

          {prediction && (

            <button
              onClick={handleReset}
              className="w-full bg-slate-600 text-white py-4 rounded-xl font-semibold text-lg flex items-center justify-center gap-3"
            >
              <RefreshCw className="w-6 h-6" />
              Try Another Image
            </button>

          )}

        </div>

      </div>

    </div>
  );
}