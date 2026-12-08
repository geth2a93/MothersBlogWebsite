
import { Outlet } from "react-router-dom";
import { Link } from "react-router-dom";
import { useEffect, useState } from "react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import {
  faFacebook,
  faInstagram,
  faXTwitter,
  faPinterest,
  faThreads,
  faBluesky,
  faLinkedin
} from "@fortawesome/free-brands-svg-icons";

export function Navbar() {
  const [logo, setLogo] = useState(null);
  const [genreOpen, setGenreOpen] = useState(false);

  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [mobileBooksOpen, setMobileBooksOpen] = useState(false);

  useEffect(() => {
    fetch("/api/website-settings")
      .then(res => res.json())
      .then(data => setLogo(data.logo))
      .catch(console.error);
  }, []);

  const [genres, setGenres] = useState([]);

  useEffect(() => {
    fetch("/api/genres")
      .then((res) => res.json())
      .then((data) => setGenres(data))
      .catch((err) => console.error("Failed to load genres:", err));
  }, []);
  

  return (

    <>
    
    <nav className="desktop-navbar">
        <div className="logo-container">
          <Link to="/" className="logo-link">
            <img src={logo} className="logo-image" />
            <span className="logo">Charlotte Bennardo</span>
          </Link>
        </div>

        <ul className="nav-links">

          <li><Link to="/about">About Me</Link></li>
          <li><Link to="/blog">My Blog</Link></li>

          <li
            className="dropdown-wrapper"
            onMouseEnter={() => setGenreOpen(true)}
            onMouseLeave={() => setGenreOpen(false)}
          >
            <Link to="/books" className="books-link">
              My Books
              <span className={`dropdown-arrow ${genreOpen ? "open" : ""}`}> ▾ </span>
            </Link>

            {genreOpen && (
              <div className="dropdown-menu">
                {genres.map((genre) => (
                  <Link
                    key={genre.id}
                    to={`/books/${genre.name.replaceAll(" ", "-")}`}
                  >
                    {genre.display}
                  </Link>
                ))}
              </div>
            )}
          </li>
          <li><Link to="/teachingresources">Teaching Resources</Link></li>
          <li><Link to="/videos">Videos</Link></li>
        </ul>
      </nav>
      
      <nav className="mobile-navbar">
      <div className="mobile-navbar-top">
        <Link to="/" className="mobile-logo-link">
          <img src={logo} className="mobile-logo-image" />
          <span className="mobile-logo">Charlotte Bennardo</span>
        </Link>

        <button
          className="hamburger-button"
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          aria-label="Toggle navigation menu"
        >
          <span></span>
          <span></span>
          <span></span>
        </button>
      </div>

      {mobileMenuOpen && (
        <div className="mobile-menu">
          <Link to="/about">About Me</Link>
          <Link to="/blog">My Blog</Link>

          <div className="mobile-books">
            <button
              className="mobile-books-button"
              onClick={() => setMobileBooksOpen(!mobileBooksOpen)}
            >
              My Books
              <span>{mobileBooksOpen ? "▲" : "▼"}</span>
            </button>

            {mobileBooksOpen && (
              <div className="mobile-genre-menu">
                {genres.map((genre) => (
                  <Link
                    key={genre.id}
                    to={`/books/${genre.name.replaceAll(" ", "-")}`}
                  >
                    {genre.display}
                  </Link>
                ))}
              </div>
            )}
          </div>

          <Link to="/teachingresources">Teaching Resources</Link>
          <Link to="/videos">Videos</Link>
        </div>
      )}
    </nav>
      </>

    
  );
}


export function Footer() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [message, setMessage] = useState("");

  const handleSubscribe = async (e) => {
    e.preventDefault();

    try {
      const response = await fetch("/api/addsub", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email: email,
          name: name,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        setMessage(data.error || "Something went wrong.");
        return;
      }

      setMessage("Successfully subscribed!");
      setName("");
      setEmail("");
    } catch (error) {
      console.error("Subscription error:", error);
      setMessage("Unable to subscribe. Please try again.");
    }
  };

  return (
    <footer className="footer">
      <div className="newsletter">
        <h3>Subscribe to my newsletter.</h3>
        <p>Sign up for news and exclusive content!</p>

        <form className="newsletter-form" onSubmit={handleSubscribe}>
          <input
            className="name-input"
            type="text"
            placeholder="Name (Optional)"
            value={name}
            onChange={(e) => setName(e.target.value)}
            maxLength={20}
            required
          />

          <div className="newsletter-row">
            <input
              className="news-input"
              type="email"
              placeholder="Example@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />

            <button className="sign-btn" type="submit">
              Sign Up
            </button>
          </div>
        </form>
        {message && <p className="newsletter-message">{message}</p>}
      </div>

      <div className="socials">
        <h3>Follow Me!</h3>

        <div className="social-links">
          <a href="https://www.facebook.com/AuthorCharlotteBennardo"  target="_blank" rel="noopener noreferrer"> <FontAwesomeIcon icon={faFacebook} /> </a>
          <a href="https://www.linkedin.com/in/charlotte-bennardo-a2223143/"  target="_blank"  rel="noopener noreferrer"><FontAwesomeIcon icon={faLinkedin} /></a>
          <a href="https://www.threads.com/@charlottebennardo"  target="_blank"  rel="noopener noreferrer"><FontAwesomeIcon icon={faThreads} /></a>
          <a href="https://x.com/charbennardo"  target="_blank"  rel="noopener noreferrer"><FontAwesomeIcon icon={faXTwitter} /></a>
          <a href="https://charbennardo.bsky.social/"  target="_blank"  rel="noopener noreferrer"><FontAwesomeIcon icon={faBluesky} /></a>
          <a href="https://www.instagram.com/charlottebennardo"  target="_blank"  rel="noopener noreferrer"><FontAwesomeIcon icon={faInstagram} /></a>
          <a href="https://pinterest.com/charlottebennaro"  target="_blank"  rel="noopener noreferrer"><FontAwesomeIcon icon={faPinterest} /></a>
        </div>
      </div>
    </footer>
  );
}

export default function Layout() {
  return (
    <div className="site-layout">
      <Navbar />

      <main className="site-main">
        <Outlet />
      </main>

      <Footer />
      </div>
  );
}
