import assert from "node:assert/strict";
import test from "node:test";
import { getContainedImageBounds, getNormalizedImagePoint } from "../src/tagCoordinates.ts";

test("maps 4:3 image clicks using its visible bounds inside a 16:9 container", () => {
  const imageBounds = getContainedImageBounds(640, 480, 640, 360);

  assert.deepEqual(imageBounds, { left: 0.125, top: 0, width: 0.75, height: 1 });
  assert.deepEqual(
    getNormalizedImagePoint(200, 180, { left: 0, top: 0, width: 640, height: 360 }, imageBounds),
    { x: 0.25, y: 0.5 },
  );
});

test("does not create points in letterbox areas", () => {
  const imageBounds = getContainedImageBounds(640, 480, 640, 360);

  assert.equal(
    getNormalizedImagePoint(40, 180, { left: 0, top: 0, width: 640, height: 360 }, imageBounds),
    null,
  );
});

test("maps ultrawide image clicks and rejects vertical letterbox areas", () => {
  const imageBounds = getContainedImageBounds(2560, 1080, 640, 360);

  assert.deepEqual(imageBounds, { left: 0, top: 0.125, width: 1, height: 0.75 });
  assert.deepEqual(
    getNormalizedImagePoint(320, 180, { left: 0, top: 0, width: 640, height: 360 }, imageBounds),
    { x: 0.5, y: 0.5 },
  );
  assert.equal(
    getNormalizedImagePoint(320, 20, { left: 0, top: 0, width: 640, height: 360 }, imageBounds),
    null,
  );
});

test("maps a 16:9 image across the full container", () => {
  const imageBounds = getContainedImageBounds(1920, 1080, 640, 360);

  assert.deepEqual(imageBounds, { left: 0, top: 0, width: 1, height: 1 });
  assert.deepEqual(
    getNormalizedImagePoint(200, 180, { left: 0, top: 0, width: 640, height: 360 }, imageBounds),
    { x: 0.3125, y: 0.5 },
  );
});

test("rejects invalid image or container dimensions", () => {
  assert.equal(getContainedImageBounds(0, 480, 640, 360), null);
  assert.equal(getContainedImageBounds(640, 480, 0, 360), null);
});
