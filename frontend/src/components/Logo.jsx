import { Link } from "react-router-dom";

export default function Logo() {
  return (
    <Link to="/" className="logo" aria-label="Aniraga home">
      <img src="/logo-mark.png" width="36" height="36" alt="" />
      <span>Aniraga</span>
    </Link>
  );
}
