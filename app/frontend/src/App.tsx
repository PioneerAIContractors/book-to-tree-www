import { lazy, Suspense } from "react";
import { Navigate, Route, Routes, useParams } from "react-router-dom";
import { LOADING, NOT_REACHED, OPEN_FROM_LINK, OPENING } from "./copy";
import Notice from "./Notice";
import { useCustomerSession } from "./session";
import WorkbenchLayout from "./workbench/WorkbenchLayout";

/* Every screen is lazy, at module scope: react-router v7 runs each navigation in a transition, and a lazy() made
   inside a component would suspend a transition that never ends. App.routes.test.ts holds the line. */
const Open = lazy(() => import("./screens/Open"));
const Home = lazy(() => import("./workbench/Home"));
const TheBook = lazy(() => import("./workbench/TheBook"));
const Person = lazy(() => import("./workbench/Person"));
const Questions = lazy(() => import("./workbench/Questions"));
const SamePair = lazy(() => import("./workbench/SamePair"));
const MyChanges = lazy(() => import("./workbench/MyChanges"));
const Download = lazy(() => import("./workbench/Download"));
const Together = lazy(() => import("./workbench/Together"));
const TeamMessages = lazy(() => import("./workbench/TeamMessages"));

function BookGate() {
  const { state } = useCustomerSession();
  const { uid } = useParams();
  if (state.status === "loading") return <Notice text={OPENING} />;
  if (state.status === "failed") return <Notice text={NOT_REACHED} />;
  if (state.status === "closed") return <Notice text={OPEN_FROM_LINK} />;
  if (uid !== state.uid) return <Navigate to={`/books/${state.uid}`} replace />;
  return <WorkbenchLayout />;
}

function FrontDoor() {
  const { state } = useCustomerSession();
  if (state.status === "open") return <Navigate to={`/books/${state.uid}`} replace />;
  return <BookGate />;
}

export default function App() {
  return (
    <Suspense fallback={<Notice text={LOADING} />}>
      <Routes>
        <Route path="/open" element={<Open />} />
        <Route path="/books/:uid" element={<BookGate />}>
          <Route index element={<Home />} />
          <Route path="book/:scan?" element={<TheBook />} />
          <Route path="people/:pid" element={<Person />} />
          <Route path="people/:pid/questions/:n" element={<Questions />} />
          <Route path="people/:pid/same-as/:other" element={<SamePair />} />
          <Route path="changes" element={<MyChanges />} />
          <Route path="download" element={<Download />} />
          <Route path="together/:pid?" element={<Together />} />
          <Route path="messages" element={<TeamMessages />} />
          <Route path="*" element={null} />
        </Route>
        <Route path="*" element={<FrontDoor />} />
      </Routes>
    </Suspense>
  );
}
