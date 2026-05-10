import React, { useState, useEffect } from 'react';
import axios from 'axios';

// Читаем базовый URL из переменной окружения (если нет – локальный хост)
const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function FoodScanner() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [predictions, setPredictions] = useState([]);
  const [editingIndex, setEditingIndex] = useState(null);
  const [editName, setEditName] = useState('');
  const [editCals, setEditCals] = useState('');
  const [history, setHistory] = useState([]);

  const onFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      setPreview(URL.createObjectURL(file));
      setPredictions([]);
      setEditingIndex(null);
    }
  };

  const handleScan = async () => {
    if (!selectedFile) return;
    const formData = new FormData();
    formData.append('file', selectedFile);
    try {
      const response = await axios.post(`${API_URL}/scan`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
          'Bypass-Tunnel-Reminder': 'true'   // для Localtunnel, если используем
        }
      });
      setPredictions(response.data.predictions);
    } catch (err) {
      alert('Ошибка при распознавании: ' + err.message);
    }
  };

  const handleSave = async (prediction, index) => {
    const name = index === editingIndex ? editName : prediction.name;
    const calories = index === editingIndex ? parseFloat(editCals) : prediction.calories_per_100g;
    if (!calories || isNaN(calories)) {
      alert('Нужно указать калории');
      return;
    }
    const payload = {
      user_id: 1,
      food_name: name,
      calories: calories,
      image_base64: preview
    };
    try {
      await axios.post(`${API_URL}/log`, payload, {
        headers: { 'Bypass-Tunnel-Reminder': 'true' }
      });
      fetchHistory();
      setSelectedFile(null);
      setPreview(null);
      setPredictions([]);
      setEditingIndex(null);
    } catch (err) {
      alert('Ошибка сохранения: ' + err.message);
    }
  };

  const fetchHistory = async () => {
    try {
      const response = await axios.get(`${API_URL}/history`, {
        params: { user_id: 1 },
        headers: { 'Bypass-Tunnel-Reminder': 'true' }
      });
      setHistory(response.data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleDelete = async (id) => {
    try {
      await axios.delete(`${API_URL}/log/${id}`, {
        headers: { 'Bypass-Tunnel-Reminder': 'true' }
      });
      fetchHistory();
    } catch (err) {
      alert('Ошибка удаления');
    }
  };

  const startEdit = (index, name, calories) => {
    setEditingIndex(index);
    setEditName(name);
    setEditCals(calories || '');
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  return (
    <div style={{ maxWidth: 600, margin: '20px auto', fontFamily: 'sans-serif' }}>
      <h2>🍽️ FoodCal Tracker</h2>
      <div style={{ marginBottom: 20 }}>
        <h3>Загрузите фото еды</h3>
        <input type="file" accept="image/*" onChange={onFileChange} />
        {preview && (
          <div style={{ marginTop: 10 }}>
            <img src={preview} alt="preview" width="150" style={{ borderRadius: 8 }} />
          </div>
        )}
        <button onClick={handleScan} disabled={!selectedFile} style={{ marginTop: 10 }}>
          Распознать
        </button>
      </div>

      {predictions.length > 0 && (
        <div>
          <h3>Что это может быть?</h3>
          {predictions.map((pred, idx) => (
            <div key={idx} style={{ border: '1px solid #ddd', padding: 10, marginBottom: 10, borderRadius: 8 }}>
              {editingIndex === idx ? (
                <>
                  <input
                    type="text" value={editName} onChange={(e) => setEditName(e.target.value)}
                    placeholder="Название блюда" style={{ marginRight: 5 }}
                  />
                  <input
                    type="number" value={editCals} onChange={(e) => setEditCals(e.target.value)}
                    placeholder="Ккал на 100г" style={{ width: 100 }}
                  />
                  <button onClick={() => setEditingIndex(null)}>Отмена</button>
                </>
              ) : (
                <>
                  <strong>{pred.name}</strong> ({(pred.confidence).toFixed(1)}%)
                  <br />
                  Калории: {pred.calories_per_100g ? `${pred.calories_per_100g} ккал/100г` : 'неизвестно'}
                  <button onClick={() => startEdit(idx, pred.name, pred.calories_per_100g)} style={{ marginLeft: 5 }}>
                    ✏️ Ред.
                  </button>
                </>
              )}
              <button
                onClick={() => handleSave(pred, idx)}
                style={{ marginLeft: 10, backgroundColor: '#4CAF50', color: 'white', border: 'none', padding: '5px 10px' }}
              >
                Сохранить
              </button>
            </div>
          ))}
        </div>
      )}

      <hr />
      <div>
        <h3>📋 История</h3>
        <button onClick={fetchHistory}>Обновить</button>
        {history.length === 0 ? (
          <p>Нет записей.</p>
        ) : (
          <ul style={{ listStyle: 'none', padding: 0 }}>
            {history.map(entry => (
              <li key={entry.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #eee', padding: '5px 0' }}>
                <span>
                  <strong>{entry.food_name}</strong> – {entry.calories} ккал
                  <br />
                  <small>{new Date(entry.created_at).toLocaleString()}</small>
                </span>
                {entry.image_base64 && (
                  <img src={entry.image_base64} alt="food" width="40" height="40" style={{ borderRadius: 4, marginLeft: 10 }} />
                )}
                <button onClick={() => handleDelete(entry.id)} style={{ color: 'red' }}>Удалить</button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

export default FoodScanner;