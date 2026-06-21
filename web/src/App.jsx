import { Routes, Route, Navigate, useLocation } from "react-router-dom";
import { AnimatePresence } from "framer-motion";
import Layout from "./components/Layout.jsx";
import Login from "./pages/Login.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import Upload from "./pages/Upload.jsx";
import Variables from "./pages/Variables.jsx";
import Hypotheses from "./pages/Hypotheses.jsx";
import Retest from "./pages/Retest.jsx";
import WaferMap from "./pages/WaferMap.jsx";
import Solvability from "./pages/Solvability.jsx";
import Actions from "./pages/Actions.jsx";
import Cost from "./pages/Cost.jsx";
import Report from "./pages/Report.jsx";

export default function App() {
  const location = useLocation();
  return (
    <AnimatePresence mode="wait">
      <Routes location={location} key={location.pathname}>
        <Route path="/" element={<Login />} />
        <Route element={<Layout />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/upload" element={<Upload />} />
          <Route path="/variables" element={<Variables />} />
          <Route path="/hypotheses" element={<Hypotheses />} />
          <Route path="/retest" element={<Retest />} />
          <Route path="/wafermap" element={<WaferMap />} />
          <Route path="/solvability" element={<Solvability />} />
          <Route path="/actions" element={<Actions />} />
          <Route path="/cost" element={<Cost />} />
          <Route path="/report" element={<Report />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AnimatePresence>
  );
}
