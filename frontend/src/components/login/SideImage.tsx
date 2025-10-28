import { lazy, Suspense } from 'react'

const TurbinaOverlay = lazy(() =>
  import('./TurbinaOverlay').then((m) => ({ default: m.TurbinaOverlay }))
)

type SideImageProps = {
  src: string
  alt?: string
  showOverlay?: boolean
  wrapperClassName?: string
  imgClassName?: string
}

export function SideImage({ src, alt = 'Imagem de destaque', showOverlay = true, wrapperClassName = '', imgClassName = '' }: SideImageProps) {
  return (
    <>
      <div className={`rounded-2xl pl-4 md:pl-8 lg:pl-16 xl:pl-24 flex items-start justify-center h-[85vh] md:h-[95vh] overflow-hidden ${wrapperClassName}`}>
        <img
          src={src}
          alt={alt}
          className={`h-[80vh] md:h-[95vh] max-w-[800px] md:max-w-[992px] object-contain ${imgClassName}`}
        />
      </div>
      {showOverlay && (
        <Suspense fallback={null}>
          <TurbinaOverlay src="/Turbina-2.png" alt="Turbina" />
        </Suspense>
      )}
    </>
  )
}


