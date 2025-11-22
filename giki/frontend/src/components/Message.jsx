// Message.jsx
// This component will render a single chat message in the UI.

export default function Message({ message }) {
  const isUser = message.sender === 'user';
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className={`max-w-[80%] rounded-lg p-3 ${
        isUser
          ? 'bg-blue-600 text-white'
          : 'bg-gray-700 text-gray-100'
      }`}>
        <p className="whitespace-pre-wrap">{message.text}</p>
        {message.sources && message.sources.length > 0 && (
          <div className="mt-2 pt-2 border-t border-gray-600 text-xs">
            <p className="text-gray-400 mb-1">Sources:</p>
            {message.sources.map((url, i) => (
              <a
                key={i}
                href={url}
                target="_blank"
                rel="noopener noreferrer"
                className="text-blue-400 hover:text-blue-300 block truncate"
              >
                {url}
              </a>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
