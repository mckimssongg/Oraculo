import axios from 'axios';

const api = axios.create({
    baseURL: 'http://localhost:8000/api/v1', // Ajustar si el puerto cambia
    timeout: 10000,
});

export default {
    async uploadReceipt(file) {
        const formData = new FormData();
        formData.append('imagen_factura', file);
        // Fecha y monto default para pasar validación, el usuario o la IA los corregirán
        formData.append('fecha', new Date().toISOString().split('T')[0]);
        formData.append('monto', '0.00'); 
        
        return api.post('/transactions/', formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        });
    },

    async getSimulation() {
        return api.get('/dashboard/simulation/');
    },

    async getTransactions() {
        return api.get('/transactions/');
    },

    async updateTransaction(id, data) {
        return api.patch(`/transactions/${id}/`, data);
    },
    
    async updateBalance(balance) {
        return api.post('/dashboard/update_balance/', { saldo_actual: balance });
    }
};
