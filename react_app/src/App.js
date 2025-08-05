import logo from './logo.svg';
import './App.css';



// Figma Pages Imports Start
import Page0 from './pages/Page0.jsx';
import Page1 from './pages/Page1.jsx';
// Figma Pages Imports End

function App() {
  return (
    <div className="App">
// Figma Pages Render Start
      <Page0 />
      <Page1/>
// Figma Pages Render End



      <header className="App-header">
        <img src={logo} className="App-logo" alt="logo" />
        <p>
          Edit <code>src/App.js</code> and save to reload.
        </p>
        <a
          className="App-link"
          href="https://reactjs.org"
          target="_blank"
          rel="noopener noreferrer"
        >
          Learn React
        </a>
      </header>
    </div>
  );
}

export default App;
