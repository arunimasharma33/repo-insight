export default function ErrorBanner({ message, code }: { message: string; code?: string }) {
  const isMistralConfigError = code === "mistral_not_configured";
  const isRateLimited = code === "github_rate_limited";

  const heading = isMistralConfigError
    ? "AI features aren't set up yet"
    : isRateLimited
    ? "GitHub is temporarily limiting requests"
    : "Something went wrong";

  return (
    <div className="rounded-lg border border-coral/40 bg-coral/10 px-4 py-3 text-sm">
      <p className="text-paper font-medium mb-1">{heading}</p>
      <p className="text-paper-dim">{message}</p>
      {isMistralConfigError && (
        <p className="text-paper-dim mt-2">
          Add your key to <code className="font-mono text-teal">backend/.env</code> as{" "}
          <code className="font-mono text-teal">MISTRAL_API_KEY</code>, then restart the backend.
        </p>
      )}
      {isRateLimited && (
        <p className="text-paper-dim mt-2">
          Add a <code className="font-mono text-teal">GITHUB_TOKEN</code> to{" "}
          <code className="font-mono text-teal">backend/.env</code> to raise the limit, then restart the backend.
        </p>
      )}
    </div>
  );
}
