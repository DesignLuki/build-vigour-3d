export interface ResponsiveRenderSize {
  displayWidth: number;
  displayHeight: number;
  drawingWidth: number;
  drawingHeight: number;
  effectivePixelRatio: number;
}

export function computeResponsiveRenderSize(
  displayWidth: number,
  displayHeight: number,
  nativePixelRatio: number,
  maxPixelCount: number,
): ResponsiveRenderSize {
  const safeDisplayWidth = Math.max(1, Math.floor(displayWidth));
  const safeDisplayHeight = Math.max(1, Math.floor(displayHeight));
  const safeNativeRatio = Number.isFinite(nativePixelRatio) && nativePixelRatio > 0 ? nativePixelRatio : 1;
  const safeMaxPixels = Number.isFinite(maxPixelCount) && maxPixelCount > 0
    ? maxPixelCount
    : safeDisplayWidth * safeDisplayHeight;

  let drawingWidth = Math.max(1, Math.floor(safeDisplayWidth * safeNativeRatio));
  let drawingHeight = Math.max(1, Math.floor(safeDisplayHeight * safeNativeRatio));
  const pixelCount = drawingWidth * drawingHeight;
  if (pixelCount > safeMaxPixels) {
    const scale = Math.sqrt(safeMaxPixels / pixelCount);
    drawingWidth = Math.max(1, Math.floor(drawingWidth * scale));
    drawingHeight = Math.max(1, Math.floor(drawingHeight * scale));
  }

  return {
    displayWidth: safeDisplayWidth,
    displayHeight: safeDisplayHeight,
    drawingWidth,
    drawingHeight,
    effectivePixelRatio: Math.min(
      drawingWidth / safeDisplayWidth,
      drawingHeight / safeDisplayHeight,
    ),
  };
}
