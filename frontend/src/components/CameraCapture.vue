<script setup>
import { ref } from 'vue';
import api from '../services/api';

const emit = defineEmits(['upload-success']);

const fileInput = ref(null);
const previewUrl = ref(null);
const selectedFile = ref(null);
const isUploading = ref(false);

const openCamera = () => {
  fileInput.value.click();
};

const handleFileChange = (event) => {
  const file = event.target.files[0];
  if (file) {
    selectedFile.value = file;
    previewUrl.value = URL.createObjectURL(file);
  }
};

const uploadImage = async () => {
  if (!selectedFile.value) return;
  
  isUploading.value = true;
  try {
    await api.uploadReceipt(selectedFile.value);
    emit('upload-success');
    // Reset
    selectedFile.value = null;
    previewUrl.value = null;
  } catch (error) {
    console.error("Upload failed", error);
    alert("Error subiendo imagen. Verifica conexión.");
  } finally {
    isUploading.value = false;
  }
};

const cancel = () => {
  selectedFile.value = null;
  previewUrl.value = null;
};
</script>

<template>
  <div class="fixed bottom-8 right-8 z-50">
    <!-- Botón Flotante Principal -->
    <button 
      v-if="!previewUrl"
      @click="openCamera"
      class="w-16 h-16 bg-green-500 hover:bg-green-400 rounded-full shadow-2xl flex items-center justify-center transition-transform hover:scale-105"
    >
      <svg xmlns="http://www.w3.org/2000/svg" class="h-8 w-8 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z" />
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 13a3 3 0 11-6 0 3 3 0 016 0z" />
      </svg>
    </button>

    <!-- Input Oculto -->
    <input 
      type="file" 
      ref="fileInput" 
      accept="image/*" 
      capture="environment" 
      class="hidden"
      @change="handleFileChange"
    >

    <!-- Modal de Previsualización -->
    <div v-if="previewUrl" class="fixed inset-0 bg-black bg-opacity-90 flex flex-col items-center justify-center p-4 z-50">
      <div class="relative w-full max-w-md bg-gray-800 rounded-2xl overflow-hidden shadow-2xl">
        <img :src="previewUrl" class="w-full h-64 object-cover" />
        
        <div class="p-6 flex flex-col gap-4">
          <h3 class="text-xl font-bold text-white text-center">¿Analizar Gasto?</h3>
          
          <button 
            @click="uploadImage" 
            :disabled="isUploading"
            class="w-full py-3 bg-green-500 hover:bg-green-600 text-white rounded-xl font-bold transition disabled:opacity-50 flex items-center justify-center"
          >
            <span v-if="isUploading" class="animate-spin mr-2">⏳</span>
            {{ isUploading ? 'Procesando...' : 'Sí, Procesar con IA' }}
          </button>
          
          <button 
            @click="cancel" 
            class="w-full py-3 bg-gray-700 hover:bg-gray-600 text-gray-300 rounded-xl font-semibold transition"
          >
            Cancelar
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
