import { Link } from "react-router-dom";
import Logo from "./Logo";

export default function Footer() {
  return (
    <footer className="site-footer">
      <div className="footer-in">
        <Logo />
        <nav aria-label="Footer">
          <Link to="/">Home</Link>
          <Link to="/browse?status=RELEASING&sort=POPULARITY_DESC">Airing</Link>
          <Link to="/browse?status=FINISHED&sort=SCORE_DESC">Completed</Link>
          <Link to="/browse?format=MOVIE">Movies</Link>
          <Link to="/schedule">Schedule</Link>
        </nav>
        <p>
          All rights reserved. &copy; {new Date().getFullYear()}{" "}
        </p>
      </div>
    </footer>
  );
}
