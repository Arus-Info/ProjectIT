<template>
  <div
    class="fixed pr-5 pt-5 w-full flex justify-end"
    @click="emit('close-event', true)"
  >
    <FeatherIcon name="x" class="text-white size-8" />
  </div>
  <div
    v-show="showPreview"
    class="flex justify-center items-center h-screen bg-black"
  >
    <img id="preview-image" />
  </div>
  <div v-if="!showPreview" class="h-screen">
    <video
      ref="video"
      autoplay
      muted
      hidden
      playsinline
      webkit-playsinline
    ></video>
    <div class="flex justify-center items-center h-screen bg-black">
      <canvas ref="canvas" :width="width" :height="height"></canvas>
    </div>
    <div
      class="fixed bottom-12 w-full flex items-center justify-between pl-10 pr-10"
    >
      <div>
        <button @click="swapCamera">
          <div>
            <SwapIcon class="h-7 w-7"></SwapIcon>
          </div>
        </button>
      </div>
      <div>
        <button @click="captureImage">
          <CameraIcon class="h-10 w-10"></CameraIcon>
        </button>
      </div>
      <div></div>
    </div>
  </div>
  <div v-else class="flex items-center flex-col pt-7 fixed bottom-12 w-full">
    <PrimaryButton @click="endCamera" :name="props.mode"> </PrimaryButton>
  </div>
</template>
<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { FeatherIcon } from 'frappe-ui'
import SwapIcon from '../pages/icons/SwapIcon.vue'
import CameraIcon from '../pages/icons/CameraIcon.vue'
import PrimaryButton from './PrimaryButton.vue'
import { showError } from '../utils/toast'

const props = defineProps({
  mode: String,
})

const emit = defineEmits(['close-event', 'capture-event'])
const video = ref(null)
const canvas = ref(null)
const ctx = ref(null)

const width = ref(window.innerWidth)
const height = ref(window.innerHeight)

const constraints = ref({
  video: {
    facingMode: 'environment',
  },
  audio: false,
})

const showPreview = ref(false)
const imageFile = ref(null)
let animationFrameId = null

onMounted(async () => {
  if (video.value && canvas.value) {
    ctx.value = canvas.value.getContext('2d')
    getCamera()
  }
})

onBeforeUnmount(() => {
  if (animationFrameId !== null) {
    cancelAnimationFrame(animationFrameId)
    animationFrameId = null
  }
  if (video.value) {
    stopCamera()
  }
})

function Draw() {
  if (!video.value || !canvas.value) return
  height.value =
    video.value.videoHeight / (video.value.videoWidth / canvas.value.width)
  ctx.value.drawImage(video.value, 0, 0, canvas.value.width, height.value)
  animationFrameId = requestAnimationFrame(Draw)
}

function stopCamera() {
  // There is no stream if the camera was not allowed or has not started yet
  const mediaStream = video.value?.srcObject
  mediaStream?.getTracks().forEach((track) => track.stop())
}

function captureImage() {
  var dataurl = canvas.value.toDataURL('image/png')
  var image = document.getElementById('preview-image')
  image.src = dataurl
  stopCamera()
  showPreview.value = true
  imageFile.value = dataURLtoFile(
    dataurl,
    `${new Date().toISOString()}_${props.mode}.png`
  )
}

function dataURLtoFile(dataurl, filename) {
  var arr = dataurl.split(','),
    mime = arr[0].match(/:(.*?);/)[1],
    bstr = atob(arr[1]),
    n = bstr.length,
    u8arr = new Uint8Array(n)
  while (n--) {
    u8arr[n] = bstr.charCodeAt(n)
  }
  return new File([u8arr], filename, { type: mime })
}

function endCamera() {
  emit('capture-event', imageFile.value)
  emit('close-event', true)
}

function swapCamera() {
  stopCamera()
  if (constraints.value.video.facingMode == 'user') {
    constraints.value.video.facingMode = 'environment'
  } else {
    constraints.value.video.facingMode = 'user'
  }
  getCamera()
}

async function getCamera() {
  let stream
  try {
    stream = await navigator.mediaDevices.getUserMedia(constraints.value)
  } catch (error) {
    showError(
      'Could not open the camera. Please allow camera access and try again.'
    )
    emit('close-event', true)
    return
  }
  // The camera screen was closed while waiting for permission
  if (!video.value) {
    stream.getTracks().forEach((track) => track.stop())
    return
  }
  video.value.srcObject = stream
  video.value.play()
  animationFrameId = requestAnimationFrame(Draw)
}
</script>
