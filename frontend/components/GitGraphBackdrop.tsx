export default function GitGraphBackdrop() {
  // A stylized `git log --graph` line: branches diverge and merge, echoing
  // what the product itself traces through a repository's history/structure.
  return (
    <svg
      viewBox="0 0 900 360"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className="absolute inset-0 w-full h-full opacity-[0.35] pointer-events-none select-none"
      aria-hidden="true"
    >
      <path
        d="M40 40 L40 320"
        stroke="#333947"
        strokeWidth="2"
      />
      <path
        d="M40 90 C 120 90, 120 140, 220 140 C 320 140, 320 190, 420 190"
        stroke="#4FB6A8"
        strokeWidth="2"
        strokeDasharray="900"
        strokeDashoffset="900"
        className="animate-dash"
      />
      <path
        d="M220 140 C 260 140, 260 90, 320 90 C 420 90, 420 60, 520 60"
        stroke="#E8A33D"
        strokeWidth="2"
        strokeDasharray="700"
        strokeDashoffset="700"
        className="animate-dash"
        style={{ animationDelay: "0.3s" }}
      />
      <path
        d="M420 190 C 480 190, 480 240, 560 240 C 680 240, 680 270, 800 270"
        stroke="#333947"
        strokeWidth="2"
        strokeDasharray="700"
        strokeDashoffset="700"
        className="animate-dash"
        style={{ animationDelay: "0.5s" }}
      />
      {[
        [40, 90, "#4FB6A8"],
        [40, 190, "#333947"],
        [220, 140, "#4FB6A8"],
        [320, 90, "#E8A33D"],
        [420, 190, "#4FB6A8"],
        [520, 60, "#E8A33D"],
        [560, 240, "#333947"],
      ].map(([cx, cy, color], i) => (
        <circle
          key={i}
          cx={cx as number}
          cy={cy as number}
          r="5"
          fill="#12141A"
          stroke={color as string}
          strokeWidth="2"
        />
      ))}
    </svg>
  );
}
