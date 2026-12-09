export type NormalizedImageBounds = {
  left: number;
  top: number;
  width: number;
  height: number;
};

export function getContainedImageBounds(
  imageWidth: number,
  imageHeight: number,
  containerWidth: number,
  containerHeight: number,
): NormalizedImageBounds | null {
  if (
    ![imageWidth, imageHeight, containerWidth, containerHeight].every(Number.isFinite)
    || imageWidth <= 0
    || imageHeight <= 0
    || containerWidth <= 0
    || containerHeight <= 0
  ) {
    return null;
  }

  const imageAspectRatio = imageWidth / imageHeight;
  const containerAspectRatio = containerWidth / containerHeight;
  if (imageAspectRatio > containerAspectRatio) {
    const height = containerAspectRatio / imageAspectRatio;
    return { left: 0, top: (1 - height) / 2, width: 1, height };
  }

  const width = imageAspectRatio / containerAspectRatio;
  return { left: (1 - width) / 2, top: 0, width, height: 1 };
}

export function getNormalizedImagePoint(
  clientX: number,
  clientY: number,
  container: Pick<DOMRect, "left" | "top" | "width" | "height">,
  imageBounds: NormalizedImageBounds,
): { x: number; y: number } | null {
  if (container.width <= 0 || container.height <= 0) return null;

  const x = (clientX - container.left) / container.width;
  const y = (clientY - container.top) / container.height;
  if (
    x < imageBounds.left
    || x > imageBounds.left + imageBounds.width
    || y < imageBounds.top
    || y > imageBounds.top + imageBounds.height
  ) {
    return null;
  }

  return {
    x: (x - imageBounds.left) / imageBounds.width,
    y: (y - imageBounds.top) / imageBounds.height,
  };
}
