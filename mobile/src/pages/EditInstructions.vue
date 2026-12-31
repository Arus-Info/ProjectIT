<template>
  <div class="pt-5 pb-5 pl-3 pr-3">
    <div class="bg-[#B9C8EA] pt-2 pb-3 text-center rounded-t-lg">
      <p class="text-[#4A6BB6] font-[600]">{{ route.params.project_name }}</p>
    </div>
    <div
      class="border-x-2 border-b-2 border-[#B9C8EA] bg-[#F5F8FF] pt-3 pb-3 pl-3 pr-3 rounded-b-lg"
    >
      <p v-if="allocationMissing" class="text-center">
        No allocation found for this project
      </p>
      <div v-if="!allocationMissing">
        <div class="bg-[#D6E1F9] w-[200px] pt-2 pb-3 pl-5 font-[400]">
          Instructions
        </div>
        <div>
          <textarea
            class="border-0 w-full h-48"
            v-model="projectInstruction"
          ></textarea>
          <div class="text-center pt-4 pb-5">
            <PrimaryButton
              name="Save"
              @click="setInstructions"
              :loading="projectAllocationInstructionResource.setValue.loading"
            ></PrimaryButton>
          </div>
        </div>
      </div>
      <div v-if="!allocationMissing">
        <div class="bg-[#D6E1F9] w-[200px] pt-2 pb-3 pl-5 font-[400]">
          Specific Instructions
        </div>
        <div>
          <div class="flex items-center gap-3 bg-white pt-4 pb-2 pl-4">
            <p>Select Employee</p>
            <Autocomplete
              v-model="employeeInstructionId"
              :options="employeeOptions"
              placeholder="Select..."
              class="w-40"
            />
          </div>
          <div v-if="employeeInstructionId">
            <textarea
              class="border-0 w-full h-48"
              v-model="employeeInstruction"
            ></textarea>
            <div class="text-center pt-4 pb-5">
              <PrimaryButton
                name="Save"
                @click="setEmployeeInstruction"
                :loading="employeeInstructionListResource.setValue.loading"
              ></PrimaryButton>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
<script setup>
import { useRoute } from 'vue-router'
import PrimaryButton from '../components/PrimaryButton.vue'
import { showSuccess, showError } from '../utils/toast'
import { getErrorMessage } from '../utils/error'
import { ref, computed, watch } from 'vue'
import { createListResource, Autocomplete } from 'frappe-ui'

const route = useRoute()

const projectInstruction = ref('')
const projectInstructionId = ref('')
const allocationMissing = ref(false)

const employeeInstruction = ref('')
const employeeInstructionId = ref(null)

const employeeInstructionListResource = createListResource({
  doctype: 'Employee Allocation Instruction',
  parent: 'Project Allocation and Instrucions',
  filters: { parent: projectInstructionId },
  fields: ['employee_name', 'name', 'instructions'],
  setValue: {
    onSuccess() {
      employeeInstructionListResource.fetch()
      showSuccess('Updated')
    },
    onError(e) {
      showError(getErrorMessage(e))
    },
  },
})

const employeeOptions = computed(() =>
  (employeeInstructionListResource.data || []).map((e) => ({
    label: e.employee_name,
    value: e.name,
  }))
)

// frappe-ui 0.1.72 (version 15) Autocomplete does not emit 'change', so watch
// the selection instead. This works on every version.
watch(employeeInstructionId, updateInstructions)

const projectAllocationInstructionResource = createListResource({
  doctype: 'Project Allocation and Instrucions',
  filters: { project_name: route.params.project_name },
  fields: ['work_instruction', 'name'],
  auto: true,
  onSuccess(d) {
    allocationMissing.value = !d.length
    if (!d.length) return
    projectInstruction.value = d[0].work_instruction
    projectInstructionId.value = d[0].name
    employeeInstructionListResource.fetch()
  },
  setValue: {
    onSuccess() {
      showSuccess('Updated')
    },
    onError(e) {
      showError(getErrorMessage(e))
    },
  },
})

function setInstructions() {
  projectAllocationInstructionResource.setValue.submit({
    name: projectInstructionId.value,
    work_instruction: projectInstruction.value,
  })
}

function setEmployeeInstruction() {
  employeeInstructionListResource.setValue.submit({
    name: employeeInstructionId.value?.value,
    instructions: employeeInstruction.value,
  })
}

function updateInstructions() {
  if (employeeInstructionId.value) {
    let instructions = employeeInstructionListResource.data.find(
      (d) => d.name === employeeInstructionId.value?.value
    )
    employeeInstruction.value = instructions.instructions
  }
}
</script>
