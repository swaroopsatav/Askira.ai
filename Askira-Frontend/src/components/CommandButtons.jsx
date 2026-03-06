const commands = [
  { cmd: '/focus', label: 'Focus' },
  { cmd: '/time', label: 'Time Management' },
  { cmd: '/study', label: 'Study Tips' },
  { cmd: '/motivate', label: 'Motivation' },
  { cmd: '/mindfulness', label: 'Mindfulness' },
];

export default function CommandButtons({ onCommand }) {
  return (
    <div className="flex gap-2 mb-2">
      {commands.map(c => (
        <button
          key={c.cmd}
          className="px-3 py-1 bg-blue-100 text-blue-700 rounded hover:bg-blue-200 transition"
          onClick={() => onCommand(c.cmd)}
        >
          {c.label}
        </button>
      ))}
    </div>
  );
} 