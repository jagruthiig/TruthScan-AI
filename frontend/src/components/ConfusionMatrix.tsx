export function ConfusionMatrix({ data }: any) {
  if (!data) return null;

  const { tp, tn, fp, fn } = data;
  const total = tp + tn + fp + fn;

  return (
    <div className="bg-slate-50 rounded-xl p-6 mt-6">
      <h3 className="text-xl font-bold text-slate-700 mb-6 text-center">
        Confusion Matrix
      </h3>

      <div className="max-w-md mx-auto">
        <div className="grid grid-cols-3 gap-2">

          <div></div>
          <div className="text-center font-semibold text-sm">
            Pred: FAKE
          </div>
          <div className="text-center font-semibold text-sm">
            Pred: REAL
          </div>

          <div className="text-right pr-2 font-semibold text-sm">
            Actual: FAKE
          </div>

          <div className="bg-green-200 p-4 text-center">
            {tn}
          </div>

          <div className="bg-red-200 p-4 text-center">
            {fp}
          </div>

          <div className="text-right pr-2 font-semibold text-sm">
            Actual: REAL
          </div>

          <div className="bg-red-200 p-4 text-center">
            {fn}
          </div>

          <div className="bg-green-200 p-4 text-center">
            {tp}
          </div>

        </div>

        <p className="text-center mt-4 text-sm">
          Accuracy: {((tp + tn) / total * 100).toFixed(2)}%
        </p>
      </div>
    </div>
  );
}