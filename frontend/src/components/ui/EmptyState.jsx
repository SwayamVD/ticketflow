export default function EmptyState({ icon, title, description, action }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 gap-3 text-center">
      {icon && <div className="text-text-faint mb-1">{icon}</div>}
      <p className="text-sm font-medium text-text-muted">{title}</p>
      {description && (
        <p className="text-xs text-text-faint max-w-xs">{description}</p>
      )}
      {action && <div className="mt-2">{action}</div>}
    </div>
  );
}
