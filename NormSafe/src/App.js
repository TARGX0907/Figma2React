import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Form1HelpChatbot from './pages/Form1HelpChatbot';
import FormWorkflowOverview from './pages/FormWorkflowOverview';
import FormCreationStepper from './pages/FormCreationStepper';
import DataPipelineCreationStepper from './pages/DataPipelineCreationStepper';
import './styles/variables.css';
import './App.css';

function App() {
  return (
    <div className="App">
      <Router>
        <Routes>
          <Route path="/" element={<Navigate to="/form" replace />} />
          <Route path="/form" element={<Form1HelpChatbot />} />
          <Route path="/workflow" element={<FormWorkflowOverview />} />
          <Route path="/form-creation" element={<FormCreationStepper />} />
          <Route path="/create" element={<FormCreationStepper />} />
          <Route path="/data-pipeline" element={<DataPipelineCreationStepper />} />
          <Route path="/pipeline-creation" element={<DataPipelineCreationStepper />} />
          <Route path="*" element={<Navigate to="/form" replace />} />
        </Routes>
      </Router>
    </div>
  );
}

export default App;