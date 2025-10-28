type TurbinaOverlayProps = {
  src: string
  alt?: string
}

export function TurbinaOverlay({ src, alt = 'Turbina' }: TurbinaOverlayProps) {
  return (
    <div className="fixed inset-0 pointer-events-none z-20">
      <img
        src={src}
        alt={alt}
        className="absolute top-[0px] left-[600px] w-80px h-80px"
      />
    </div>
  )
}
