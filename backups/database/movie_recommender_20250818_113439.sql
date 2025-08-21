--
-- PostgreSQL database dump
--

-- Dumped from database version 14.17 (Homebrew)
-- Dumped by pg_dump version 14.17 (Homebrew)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: vector; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public;


--
-- Name: EXTENSION vector; Type: COMMENT; Schema: -; Owner: 
--

COMMENT ON EXTENSION vector IS 'vector data type and ivfflat and hnsw access methods';


--
-- Name: column_exists(text, text); Type: FUNCTION; Schema: public; Owner: nguyenhuutan
--

CREATE FUNCTION public.column_exists(tbl text, col text) RETURNS boolean
    LANGUAGE plpgsql
    AS $$
BEGIN
    RETURN EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_name = tbl
        AND column_name = col
    );
END;
$$;


ALTER FUNCTION public.column_exists(tbl text, col text) OWNER TO nguyenhuutan;

--
-- Name: test_vector_operators(); Type: FUNCTION; Schema: public; Owner: nguyenhuutan
--

CREATE FUNCTION public.test_vector_operators() RETURNS boolean
    LANGUAGE plpgsql
    AS $$
DECLARE
    distance float;
BEGIN
    -- Try creating a temporary table with vectors
    CREATE TEMPORARY TABLE IF NOT EXISTS vector_test_global (
        id serial primary key,
        embedding vector(3)
    );
    
    -- Insert some test vectors
    BEGIN
        INSERT INTO vector_test_global (embedding) VALUES ('[1,2,3]'), ('[4,5,6]');
    EXCEPTION WHEN unique_violation THEN
        -- Ignore if rows already exist
    END;
    
    -- Test the cosine distance operator
    SELECT embedding <=> '[1,2,3]'::vector INTO distance FROM vector_test_global LIMIT 1;
    
    -- Clean up (optional)
    -- DROP TABLE vector_test_global;
    
    RETURN TRUE;
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'Vector operator test failed: %', SQLERRM;
    RETURN FALSE;
END;
$$;


ALTER FUNCTION public.test_vector_operators() OWNER TO nguyenhuutan;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: actors; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.actors (
    actor_id integer NOT NULL,
    name character varying(100)
);


ALTER TABLE public.actors OWNER TO postgres;

--
-- Name: actors_actor_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.actors_actor_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.actors_actor_id_seq OWNER TO postgres;

--
-- Name: actors_actor_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.actors_actor_id_seq OWNED BY public.actors.actor_id;


--
-- Name: favorites; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.favorites (
    id integer NOT NULL,
    user_id integer,
    movie_id integer,
    added_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.favorites OWNER TO postgres;

--
-- Name: favorites_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.favorites_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.favorites_id_seq OWNER TO postgres;

--
-- Name: favorites_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.favorites_id_seq OWNED BY public.favorites.id;


--
-- Name: friends; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.friends (
    id integer NOT NULL,
    user_id integer,
    friend_id integer,
    status character varying(20) DEFAULT 'pending'::character varying,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.friends OWNER TO postgres;

--
-- Name: friends_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.friends_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.friends_id_seq OWNER TO postgres;

--
-- Name: friends_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.friends_id_seq OWNED BY public.friends.id;


--
-- Name: genres; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.genres (
    genre_id integer NOT NULL,
    name character varying(50)
);


ALTER TABLE public.genres OWNER TO postgres;

--
-- Name: genres_genre_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.genres_genre_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.genres_genre_id_seq OWNER TO postgres;

--
-- Name: genres_genre_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.genres_genre_id_seq OWNED BY public.genres.genre_id;


--
-- Name: movie_actor; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.movie_actor (
    movie_id integer,
    actor_id integer
);


ALTER TABLE public.movie_actor OWNER TO postgres;

--
-- Name: movie_genre; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.movie_genre (
    movie_id integer,
    genre_id integer
);


ALTER TABLE public.movie_genre OWNER TO postgres;

--
-- Name: movie_genres; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.movie_genres (
    movie_id integer NOT NULL,
    genre_id integer NOT NULL
);


ALTER TABLE public.movie_genres OWNER TO postgres;

--
-- Name: movie_reviews; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.movie_reviews (
    review_id integer NOT NULL,
    user_id integer,
    movie_id integer,
    review_text text,
    rating double precision,
    created_at timestamp without time zone,
    sentiment character varying(20),
    sentiment_score double precision,
    sentiment_details jsonb
);


ALTER TABLE public.movie_reviews OWNER TO postgres;

--
-- Name: movie_reviews_review_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.movie_reviews_review_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.movie_reviews_review_id_seq OWNER TO postgres;

--
-- Name: movie_reviews_review_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.movie_reviews_review_id_seq OWNED BY public.movie_reviews.review_id;


--
-- Name: movies; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.movies (
    movie_id integer NOT NULL,
    tmdb_id integer,
    title character varying(255) NOT NULL,
    description text,
    poster_url character varying(512),
    trailer_youtube_id character varying(20),
    release_year integer,
    rating double precision,
    director character varying(255),
    description_embedding public.vector
);


ALTER TABLE public.movies OWNER TO postgres;

--
-- Name: movies_movie_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.movies_movie_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.movies_movie_id_seq OWNER TO postgres;

--
-- Name: movies_movie_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.movies_movie_id_seq OWNED BY public.movies.movie_id;


--
-- Name: search_history; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.search_history (
    id integer NOT NULL,
    user_id integer,
    query_text character varying(255),
    "timestamp" timestamp without time zone,
    results_count integer,
    results_clicked jsonb
);


ALTER TABLE public.search_history OWNER TO postgres;

--
-- Name: search_history_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.search_history_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.search_history_id_seq OWNER TO postgres;

--
-- Name: search_history_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.search_history_id_seq OWNED BY public.search_history.id;


--
-- Name: shared_recommendations; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.shared_recommendations (
    id integer NOT NULL,
    user_id integer,
    recipient_id integer,
    movie_id integer,
    message text,
    created_at timestamp with time zone DEFAULT now(),
    viewed boolean DEFAULT false
);


ALTER TABLE public.shared_recommendations OWNER TO postgres;

--
-- Name: shared_recommendations_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.shared_recommendations_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.shared_recommendations_id_seq OWNER TO postgres;

--
-- Name: shared_recommendations_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.shared_recommendations_id_seq OWNED BY public.shared_recommendations.id;


--
-- Name: user_preferences; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.user_preferences (
    user_id integer NOT NULL,
    preferred_genres jsonb,
    preferred_era jsonb,
    preferred_directors jsonb,
    max_movie_length integer,
    updated_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.user_preferences OWNER TO postgres;

--
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    user_id integer NOT NULL,
    email character varying(100),
    username character varying(50),
    hashed_password character varying(255),
    created_at timestamp without time zone,
    profile_embedding public.vector(1536)
);


ALTER TABLE public.users OWNER TO postgres;

--
-- Name: users_user_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.users_user_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.users_user_id_seq OWNER TO postgres;

--
-- Name: users_user_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.users_user_id_seq OWNED BY public.users.user_id;


--
-- Name: view_history; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.view_history (
    id integer NOT NULL,
    user_id integer,
    movie_id integer,
    viewed_at timestamp without time zone,
    watch_duration integer,
    completed boolean,
    watch_progress double precision DEFAULT 0.0
);


ALTER TABLE public.view_history OWNER TO postgres;

--
-- Name: view_history_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.view_history_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.view_history_id_seq OWNER TO postgres;

--
-- Name: view_history_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.view_history_id_seq OWNED BY public.view_history.id;


--
-- Name: watch_later; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.watch_later (
    id integer NOT NULL,
    user_id integer,
    movie_id integer,
    added_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.watch_later OWNER TO postgres;

--
-- Name: watch_later_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.watch_later_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.watch_later_id_seq OWNER TO postgres;

--
-- Name: watch_later_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.watch_later_id_seq OWNED BY public.watch_later.id;


--
-- Name: actors actor_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.actors ALTER COLUMN actor_id SET DEFAULT nextval('public.actors_actor_id_seq'::regclass);


--
-- Name: favorites id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.favorites ALTER COLUMN id SET DEFAULT nextval('public.favorites_id_seq'::regclass);


--
-- Name: friends id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.friends ALTER COLUMN id SET DEFAULT nextval('public.friends_id_seq'::regclass);


--
-- Name: genres genre_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.genres ALTER COLUMN genre_id SET DEFAULT nextval('public.genres_genre_id_seq'::regclass);


--
-- Name: movie_reviews review_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movie_reviews ALTER COLUMN review_id SET DEFAULT nextval('public.movie_reviews_review_id_seq'::regclass);


--
-- Name: movies movie_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movies ALTER COLUMN movie_id SET DEFAULT nextval('public.movies_movie_id_seq'::regclass);


--
-- Name: search_history id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.search_history ALTER COLUMN id SET DEFAULT nextval('public.search_history_id_seq'::regclass);


--
-- Name: shared_recommendations id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.shared_recommendations ALTER COLUMN id SET DEFAULT nextval('public.shared_recommendations_id_seq'::regclass);


--
-- Name: users user_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users ALTER COLUMN user_id SET DEFAULT nextval('public.users_user_id_seq'::regclass);


--
-- Name: view_history id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.view_history ALTER COLUMN id SET DEFAULT nextval('public.view_history_id_seq'::regclass);


--
-- Name: watch_later id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.watch_later ALTER COLUMN id SET DEFAULT nextval('public.watch_later_id_seq'::regclass);


--
-- Data for Name: actors; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.actors (actor_id, name) FROM stdin;
1	Iman Benson
2	Clark Gregg
3	Jim Meskimen
4	Andrea Savage
5	Devon Bostick
6	Ice Cube
7	Nicole Pulliam
8	Michael O'Neill
9	Eva Longoria
10	Henry Hunter Hall
11	Bechir Sylvain
12	Scarlett Johansson
13	David Iacono
14	Mahershala Ali
15	Audrina Miranda
16	Jonathan Bailey
17	Rupert Friend
18	Manuel Garcia-Rulfo
19	Luna Blaise
20	Philippine Velge
21	Jonathan Pryce
22	Ben Kingsley
23	Jonah Hauer-King
24	Emily Beecham
25	Claes Bang
26	Rafe Spall
27	Solly McLeod
28	Ellie Bamber
29	Connor Swindells
30	Golshifteh Farahani
31	Stanley White Jr.
32	Linds Edwards
33	Michael Irby
34	Tyler Galpin
35	Brianna Hildebrand
36	Dawson Towery
37	David B. Meadows
38	Max Martini
39	Linda Hamilton
40	LaMonica Garrett
41	Alan Aruna
42	Yuen Bun
43	Hu Jun
44	Xiao Zhan
45	Tony Leung Ka-fai
46	Zhang Wenxin
47	Ada Choi Siu-Fan
48	Sabrina Zhuang
49	Bayaertu
50	Wu Hsing-Guo
51	Marshawn Lynch
52	Jack Kesy
53	Keke Palmer
54	Joe Anoaʻi
55	Eddie Murphy
56	Jef Holbrook
57	Pete Davidson
58	Andrew Dice Clay
59	Ismael Cruz Cordova
60	Bronwyn James
61	Gabriel Howell
62	Nico Parker
63	Murray McArthur
64	Peter Serafinowicz
65	Mason Thames
66	Julian Dennison
67	Nick Frost
68	Harry Trevaldwyn
69	Gerard Butler
70	Yoshitsugu Matsuoka
71	Akari Kito
72	Kengo Kawanishi
73	Katsuyuki Konishi
74	Reina Ueda
75	Nobuhiko Okamoto
76	Takahiro Sakurai
77	Hiro Shimono
78	Natsuki Hanae
79	Toshihiko Seki
80	Dawn Olivieri
81	Alex Mallari Jr.
82	Ana Sarem
83	Sala Baker
84	Michael Jai White
85	Aimee Stolte
86	Benjamin Joel Arcé
87	Mike Gassaway
88	Damon Runyan
89	Aleks Paunovic
90	Gilles Marini
91	Kelsey Grammer
92	William Moseley
93	Joe Anderson
94	Pooch Hall
95	Yu Shi
96	Nashi
97	Huang Bo
98	Narana Erdyneeva
99	Ci Sha
100	Han Pengyi
101	Kris Phillips
102	Chen Muchi
103	Wu Yafan
104	Alden Ehrenreich
105	Benedict Wong
106	Amy Madigan
107	Whitmer Thomas
108	Julia Garner
109	Callie Schuttera
110	Josh Brolin
111	Austin Abrams
112	Toby Huss
113	Cary Christopher
114	Baker Chase Powell
115	Alex Rinehart
116	Mike Ferguson
117	Katarina Leigh Waters
118	Shannon Ritch
119	Tank Jones
120	Abigail Spear
121	Sadie Katz
122	Christian Howard
123	Jazlyn Nicolette Sward
124	Zhang Jiaming
125	Lu Yanting
126	Yang Wei
127	Joseph
128	Han Mo
129	Yu Chen
130	Zhou Yongxi
131	Chen Hao
132	Lu Qi
133	Wang Deshun
134	Jen Van Epps
135	Timm Sharp
136	Amie Donald
137	Violet McGraw
138	Allison Williams
139	Aristotle Athari
140	Jenna Davis
141	Brian Jordan Alvarez
142	Jemaine Clement
143	Ivanna Sakhno
144	Tia Carrere
145	Maia Kealoha
146	Amy Hill
147	Zach Galifianakis
148	Kaipo Dudoit
149	Courtney B. Vance
150	Hannah Waddingham
151	Billy Magnussen
152	Sydney Agudong
153	Chris Sanders
154	Esmé Kingdom
155	Yadier Fernández
156	Romina Cocca
157	Catherine McCormack
158	Nikhil Parmar
159	Poppy Gilbert
160	Sofia Carson
161	Corey Mylchreest
162	Dougray Scott
163	Nicholas Hoult
164	Edi Gathegi
165	Rachel Brosnahan
166	David Corenswet
167	María Gabriela de Faría
168	Skyler Gisondo
169	Alan Tudyk
170	Nathan Fillion
171	Grace Chan
172	Isabela Merced
173	Joseph Quinn
174	Mark Gatiss
175	Paul Walter Hauser
176	Vanessa Kirby
177	Ralph Ineson
178	Sarah Niles
179	Ebon Moss-Bachrach
180	Pedro Pascal
181	Natasha Lyonne
182	David Howard Thornton
183	Julia Schroeder
184	Jarlath Conroy
185	Brian Scolaro
186	Kailey Hyman
187	Allison Pittel
188	Rumi C. Jean-Louis
189	Jesse Posey
190	Amy Schumacher
191	Poonam Basu
192	Aaron Wang
193	Sadie Stanley
194	Aramis Knight
195	Olivia Yang Avis
196	Ben Wang
197	Wyatt Oleff
198	Ming-Na Wen
199	Joshua Jackson
200	Jackie Chan
201	Ralph Macchio
202	Rocco Haynes
203	Jack O'Connell
204	Ralph Fiennes
205	Chi Lewis-Parry
206	Edvin Ryding
207	Aaron Taylor-Johnson
208	Christopher Fulford
209	Alfie Williams
210	Jodie Comer
211	Stella Gonet
212	Yunjin Kim
213	Ji-young Yoo
214	May Hong
215	Arden Cho
216	Daniel Dae Kim
217	Liza Koshy
218	Joel Kim Booster
219	Ken Jeong
220	Ahn Hyo-seop
221	Lee Byung-hun
222	Bernard Curry
223	Fan Bingbing
224	Marcus Thomas
225	Mahesh Jadu
226	Grace O'Sullivan
227	Amelia Bishop
228	Shivantha Wijesinha
229	Saksham Sharma
230	Geoff Morrell
231	Liam Neeson
232	Daniel Gillies
233	Lisandro Morales
234	Dylan Tacuri
235	Segundo Fuérez
236	Jett Klyne
237	Sara Canning
238	Alejandro Fajardo
239	Jimmy Kimmel
240	Octavia Spencer
241	Amy Sedaris
242	Nick Offerman
243	Sandra Oh
244	Dan Levy
245	James Corden
246	Rihanna
247	JP Karliak
248	Lance Reddick
249	Anjelica Huston
250	Keanu Reeves
251	Catalina Sandino Moreno
252	Ava McCarthy
253	Ana de Armas
254	Juliet Doherty
255	Ian McShane
256	Norman Reedus
257	Gabriel Byrne
258	Danielle Ronald
259	Bruno Cryan
260	Connor Powles
261	Atlanta Moreno
262	Kyle Jordan
263	Steven Murphy
264	Fyn Phoenixx
265	Eva Ray
266	Karolina Ugrenyuk
267	Emily Mogilner
268	Benny Safdie
269	Lavell Crawford
270	Adam Sandler
271	Haley Joel Osment
272	Dennis Dugan
273	Julie Bowen
274	Christopher McDonald
275	John Daly
276	Bad Bunny
277	Ben Stiller
278	Rya Kihlstedt
279	Teo Briones
280	Owen Patrick Joyner
281	Alex Zahara
282	Kaitlyn Santa Juana
283	April Telek
284	Richard Harmon
285	Tony Todd
286	Andrew Tinpo Lee
287	Anna Lore
288	Stephen Dorff
289	Anna Camp
290	Sherry Cola
291	Gigi Zumbado
292	Anna Chlumsky
293	Rebel Wilson
294	Da'Vine Joy Randolph
295	Colleen Camp
296	Sam Huntington
297	Tony Cortez
298	Yosef Kasnetzkov
299	Eli Jeffree Zen
300	Danny Oliva
301	Antoni Corone
302	Andrei Kopilov
303	Shayna Bofill
304	Jassmine Perez
305	Kim Jong-soo
306	Sul Kyung-gu
307	Seo Hyun-woo
308	Park So-dam
309	Park Hae-soo
310	Kim Hye-ok
311	Esom
312	Kim Dong-hee
313	Lee Hanee
314	Lee Zoo-young
315	Joaquin Phoenix
316	Emma Stone
317	Austin Butler
318	Micheal Ward
319	Deirdre O'Connell
320	Cameron Mann
321	Matt Gomez Hidaka
322	Luke Grimes
323	Amélie Hoeferle
324	Yoson An
325	Theo Rossi
326	Clyde Kusatsu
327	Art Newkirk
328	Kavi Raz
329	Danni Wang
330	Carson Minniear
331	Arielle Kebbel
332	Jake McLaughlin
333	Miki Ishikawa
334	Timothy V. Murphy
335	Kevin James
336	Maximilian Osinski
337	Miroslav Barnyashev
338	Luis Guzmán
339	Melissa Leo
340	Francis Cronin
341	Christina Ricci
342	Solomon Hughes
343	Joey Diaz
344	Lewis Pullman
345	Wyatt Russell
346	Olga Kurylenko
347	Wendell Pierce
348	Hannah John-Kamen
349	Sebastian Stan
350	David Harbour
351	Geraldine Viswanathan
352	Florence Pugh
353	Julia Louis-Dreyfus
354	Miranda Cosgrove
355	Dean Collins
356	Dennis Quaid
357	Tyler Patrick Jones
358	Rene Russo
359	Danielle Panabaker
360	Haley Ramm
361	Katija Pevec
362	Drake Bell
363	Sean Faris
364	Haley Hudson
365	Julia Butters
366	Manny Jacinto
367	Lindsay Lohan
368	Jamie Lee Curtis
369	Christina Vidal
370	Maitreyi Ramakrishnan
371	Sophia Hammons
372	Mark Harmon
373	Chad Michael Murray
374	Henry Czerny
375	Simon Pegg
376	Pom Klementieff
377	Hayley Atwell
378	Esai Morales
379	Holt McCallany
380	Janet McTeer
381	Ving Rhames
382	Tom Cruise
383	Corteon Moore
384	Judah Mackey
385	Aurora Perrineau
386	Nick Epper
387	Larry Cedar
388	Jocelin Donahue
389	Titus Welliver
390	Jonathan Howard
391	Brady Hepner
392	Paul Wong
393	Sven Ironside
394	Nikki Amuka-Bird
395	Julia Pilkington
396	Nicholas Gleaves
397	Seonwoo Kim
398	Ghion Layug
399	Christy Imperial
400	Yda Manzano
401	Jem Milton
402	Candy Veloso
403	Charlotte Weston
404	Jon Voight
405	Philip Winchester
406	Adam Woodward
407	Tim Fellingham
408	Anaya Yalamov
409	Charlotte Vega
410	Jeff Alexander
411	Nathan Cooper
412	Marton Csokas
413	Kerry Condon
414	Joseph Balderrama
415	Will Merrick
416	Tobias Menzies
417	Javier Bardem
418	Damson Idris
419	Brad Pitt
420	Kim Bodnia
421	Abdul Salis
422	Danielle Brooks
423	Anthony Ramos
424	Zazie Beetz
425	Sam Rockwell
426	Richard Ayoade
427	Maria Bakalova
428	Craig Robinson
429	Marc Maron
430	Awkwafina
431	Romana Vrede
432	Victoria Koblenko
433	Daniël Kolf
434	Florence Vos Weeda
435	Jandino Asporaat
436	Teun Kuilboer
437	Ferdi Stofmeel
438	Werner Kolf
439	Juliette van Ardenne
440	Mark Rietman
441	Sunisith
442	Surabhi Prabhavathi
443	Kamakshi Bhaskarla
444	Vishwak Sen
445	Babloo Prithiveeraj
446	Vineet Kumar
447	Ravi Mariya
448	Prudhviraj
449	Abhimanyu Singh
450	Akanksha Sharma
451	Tae Hee
452	Jung In
453	Lee Soo
454	James
455	Ren Junpeng
456	He Yuxiang
457	Da Hai
458	Brendan Bacon
459	Sally-Anne Upton
460	Sora Wong
461	Billy Barratt
462	Kathryn Adams
463	Sally Hawkins
464	Jonah Wren Phillips
465	Brian Godfrey
466	Stephen Phillips
467	Mischa Heywood
468	Tade Adebajo
469	Kelly Rian Sanson
470	Jenny Miller
471	Keith Eyles
472	Theresa Shangazhike
473	Nichaela Farrell
474	Alina Desmond
475	Charlotte Coleman
476	Natasha Tosini
477	Stephen Staley
478	Rachel House
479	Emma Myers
480	Jason Momoa
481	Moana Williams
482	Jack Black
483	Sebastian Eugene Hansen
484	Allan Henry
485	Bram Scott-Breheny
486	Jennifer Coolidge
487	Wim van Damme
488	Floor Wyns
489	Zoë Winters
490	Dasha Nekrasova
491	Eddie Cahill
492	Marin Ireland
493	Sawyer Spielberg
494	Chris Evans
495	Louisa Jacobson
496	Dakota Johnson
497	Emmy Wheeler
498	Jack Quaid
499	Stephen Root
500	John Cena
501	Paddy Considine
502	Aleksandr Kuznetsov
503	Carla Gugino
504	Priyanka Chopra Jonas
505	Idris Elba
506	Richard Coyle
507	Brad Moore
508	Lila Lasso
509	Tamsin Dean
510	Jaime Winstone
511	Marina Lazaris
512	Richard Cotton
513	Gledisa Arthur
514	Chiara D'Anna
515	Nick Golterman
516	Vincent Visser
517	Nienke Plas
518	Sonia Eijken
519	Maurits Delchot
520	Britt Scholte
521	Gio Latooy
522	Marouane Meftah
523	Horace Cohen
524	Bardo Ellens
525	Asami Morikawa
526	Nana Asada
527	Kōji Yashiro
528	Kei Ogawa
529	Masataka Naruse
530	Kenji Shimamura
531	Noriaki Sugiyama
532	Ayako Kawasumi
533	Kana Ueda
534	Noriko Shitaya
535	Yuu Asakawa
536	Masane Tsukayama
537	Junichi Suwabe
538	Mai Kadowaki
539	Miki Ito
540	Jouji Nakata
541	Charlize Theron
542	Matthias Schoenaerts
543	Veronica Ngo
544	KiKi Layne
545	Uma Thurman
546	Marwan Kenzari
547	Luca Marinelli
548	Henry Golding
549	Chiwetel Ejiofor
550	Kamil Nożyński
551	Tom Bell
552	Edmund Kingsley
553	Nathaniel Parker
554	Amara Karan
555	Mark Rowley
556	Georgina Campbell
557	Janis Ahern
558	Eamon Farren
559	Eliza Glock
560	Enrico Natale
561	Patrick Fabian
562	Ritchie Montgomery
563	Abigail Cowen
564	Ashley Greene
565	Al Pacino
566	Meadow Williams
567	María Camila Giraldo
568	Dan Stevens
569	Patricia Heaton
570	Alison Brie
571	Sarah Lang
572	Aljin Abella
573	Mia Morrissey
574	Francesca Waters
575	Damon Herriman
576	Karl Richmond
577	Rob Brown
578	Dave Franco
579	Jack Kenny
580	Josh Cruddas
581	Jacqueline Byers
582	David Haysom
583	Emily James
584	Sofia Skates
585	Shaun Johnston
586	Cara Azevedo
587	Alexis McKenna
588	Adrian Hough
589	Mark O'Brien
590	Salma Saleh
591	Rafia Aridi
592	Hiam Abbass
593	Merab Ninidze
594	Isla Gie
595	Cokey Falkow
596	Jason Statham
597	Arianna Rivas
598	Jason Flemyng
599	Noemi Gonzalez
600	Michael Peña
601	Korrina Rico
602	Randy Couture
603	Denise Richards
604	Arifin Putra
605	Silvio Simac
606	Cuba Gooding Jr.
607	Lee Kholafai
608	Josh Burdett
609	Michael Teh
610	Greg Canestrari
611	Kenta Miyake
612	Keisuke Komoto
613	Yuuki Shin
614	Masaya Fukunishi
615	Tessyo Genda
616	Fairouz Ai
617	Sayaka Senbongi
618	Wataru Katoh
619	Asami Seto
620	Jai Courtney
621	Ella Newton
622	Josh Heuston
623	Ali Basoka
624	Hassie Harrison
625	Carly Haynes
626	Dylan Eastland
627	Rob Carlton
628	Liam Greinke
629	Michael Goldman
630	Pamela Anderson
631	Eddie Yu
632	Michael Beasley
633	CCH Pounder
634	Kevin Durand
635	Moses Jones
636	Danny Huston
637	Adrian Martinez
638	Danny Sapani
639	Caitríona Balfe
640	Jon Bernthal
641	Laurence Fishburne
642	Julianne Nicholson
643	Rami Malek
644	Michael Stuhlbarg
645	Rose Matafeo
646	Khaleesi Lambert-Tsuda
647	Auliʻi Cravalho
648	Awhimai Fraser
649	David Fane
650	Dwayne Johnson
651	Hualālai Chung
652	Temuera Morrison
653	Nicole Scherzinger
654	Michelle Buteau
655	Fred Armisen
656	Bobby Moynihan
657	River Gallo
658	Beck Bennett
659	Adam Devine
660	Kathryn Hahn
661	Aaron LaPlante
662	Scott Weil
663	Hailee Steinfeld
664	Miles Caton
665	Michael B. Jordan
666	Delroy Lindo
667	Jayme Lawson
668	Yao
669	Omar Benson Miller
670	Li Jun Li
671	Wunmi Mosaku
672	Nicole Wallace
673	Víctor Varona
674	Gabriel Guevara
675	Adriana Ubani
676	Ivan Massagué
677	Marta Hazas
678	Fran Berenguer
679	Mariano Venancio
680	Iván Sánchez
681	Eva Ruiz
682	Trine Dyrholm
683	Ari Alexander
684	Tessa Hoder
685	Magnus von Horn
686	Vic Carmen Sonne
687	Anna Terpiłowska
688	Besir Zeciri
689	Joachim Fjelstrup
690	Ava Knox Martin
691	Søren Sætter-Lassen
692	Anthony Mackie
693	Shira Haas
694	Jóhannes Haukur Jóhannesson
695	Liv Tyler
696	Xosha Roquemore
697	Harrison Ford
698	Tim Blake Nelson
699	Giancarlo Esposito
700	Carl Lumbly
701	Danny Ramirez
702	Daniella Pineda
703	Andrew Howard
704	J.K. Simmons
705	Ben Affleck
706	Robert Morgan
707	Cynthia Addai-Robinson
708	Grant Harvey
709	Allison Robertson
710	Alison Wright
711	Christopher Lloyd
712	RZA
713	John Ortiz
714	Gage Munroe
715	Connie Nielsen
716	Sharon Stone
717	Colin Hanks
718	Paisley Cadorath
719	Colin Salmon
720	Bob Odenkirk
721	Clare Barrett
722	Grace Collender
723	Charlotte Bradley
724	Jim Cunningham
725	Peadar Cox
726	Dorothy Duffy
727	Tara Breathnach
728	Alexandra Bustryzhickaya
729	Clare Monnelly
730	Bríd Ní Neachtain
731	Lee Majdoub
732	Tika Sumpter
733	Adam Pally
734	Ben Schwartz
735	Jim Carrey
736	Colleen O'Shaughnessey
737	James Marsden
738	Krysten Ritter
739	Ellen Burstyn
740	Matthew McConaughey
741	Michael Caine
742	Wes Bentley
743	Casey Affleck
744	John Lithgow
745	Anne Hathaway
746	Topher Grace
747	Mackenzie Foy
748	Jessica Chastain
749	Borys Szyc
750	Mariusz Szczygieł
751	Monika Pikuła
752	Grzegorz Pawlak
753	Małgorzata Kożuchowska
754	Helena Englert
755	Mikołaj Wachowski
756	Arkadiusz Jakubik
757	Piotr Polak
758	Karol Strasburger
759	Vanessa Ifediora
760	Rob Delaney
761	Stuart Graham
762	Konstantine Roinishvili
763	George Lasha
764	Ella Balinska
765	Armin Karima
766	Steve Coogan
767	Sofía Vergara
768	Pierre Coffin
769	Steve Carell
770	Dana Gaier
771	Madison Polan
772	Kristen Wiig
773	Will Ferrell
774	Chris Renaud
775	Valentina Latyna Plascencia
776	Samantha Lorraine
777	Mariana Garzón Toro
778	Christian Gnecco Quintero
779	Jacob Rodriguez
780	Gabriel Iglesias
781	Jacqueline Obradors
782	Acston Luca Porto
783	María Cecilia Botero
784	Oliver Trevena
785	William Houston
786	Ruta Gedmintas
787	Sigourney Weaver
788	Anya Taylor-Joy
789	Julianna Kurokawa
790	Kobna Holdbrook-Smith
791	James Marlowe
792	Miles Teller
793	Ṣọpẹ́ Dìrísù
794	Madeleine Wade
795	Sal V. Miers
796	Jay Smooth
797	Eve Marlowe
798	Damian T. Raven
799	Karlie Montana
800	Kira Noir
801	Kyle Knies
802	Rash Flores
803	Robb Guinto
804	JC Tan
805	Ali Asistio
806	Vincent Muller
807	Carson MacCormac
808	Aaron Abrams
809	Ayo Solanke
810	Katie Douglas
811	Alexandre Martin Deakin
812	Cassandra Potenza
813	Will Sasso
814	Verity Marks
815	Tomoya Maeno
816	Shingo Mizusawa
817	Ami201
818	Joey Iwanaga
819	Rina Takeda
820	Kento Nagao
821	Yo Oizumi
822	Hannya
823	Wakana Matsumoto
824	Yuya Endo
825	Antonie Formanová
826	Eliška Křenková
827	Martin Hofmann
828	Matyáš Řezníček
829	Hana Vagnerová
830	Hynek Čermák
831	Dafne Keen
832	Emma Corrin
833	Matthew Macfadyen
834	Leslie Uggams
835	Jennifer Garner
836	Morena Baccarin
837	Ryan Reynolds
838	Hugh Jackman
839	Jon Favreau
840	Ayo Edebiri
841	Liza Lapira
842	Phyllis Smith
843	Maya Hawke
844	Amy Poehler
845	Grace Lu
846	Lewis Black
847	Tony Hale
848	Kensington Tallman
849	Lilimar
850	Will Coombs
851	Christopher Heyerdahl
852	Adam Moryto
853	Jacob Tremblay
854	Martin Freeman
855	Gavin Rodger
856	Taylor Schilling
857	Kyle Breitkopf
858	Clare Coulter
859	Lauren Holt
860	Damien C. Haas
861	Louis Ozawa
862	Alessa Luz Martinez
863	Jeff Leach
864	Rick Gonzalez
865	Doug Cockle
866	Lindsay LaVanchy
867	Cherami Leigh
868	Michael Biehn
\.


--
-- Data for Name: favorites; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.favorites (id, user_id, movie_id, added_at) FROM stdin;
\.


--
-- Data for Name: friends; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.friends (id, user_id, friend_id, status, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: genres; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.genres (genre_id, name) FROM stdin;
1	Science Fiction
2	Thriller
3	Action
4	Adventure
5	History
6	Drama
7	Horror
8	Comedy
9	Crime
10	Fantasy
11	Family
12	Animation
13	War
14	Mystery
15	Romance
16	Music
17	Western
18	Documentary
\.


--
-- Data for Name: movie_actor; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.movie_actor (movie_id, actor_id) FROM stdin;
1	5
1	6
1	8
1	1
1	7
1	3
1	9
1	4
1	10
1	2
2	20
2	15
2	16
2	13
2	17
2	11
2	18
2	12
2	19
2	14
3	27
3	23
3	30
3	24
3	28
3	25
3	22
3	26
3	21
3	29
4	34
4	37
4	32
4	40
4	35
4	38
4	33
4	31
4	36
4	39
5	43
5	50
5	45
5	48
5	42
5	46
5	49
5	44
5	41
5	47
6	57
6	51
6	55
6	58
6	53
6	59
6	9
6	56
6	52
6	54
7	69
7	61
7	64
7	67
7	60
7	62
7	65
7	68
7	63
7	66
8	74
8	77
8	72
8	70
8	75
8	78
8	73
8	79
8	76
8	71
9	87
9	81
9	84
9	85
9	83
9	88
9	80
9	82
9	86
9	89
10	92
10	90
10	93
10	91
10	94
11	96
11	50
11	100
11	103
11	98
11	95
11	101
11	97
11	99
11	102
12	110
12	113
12	105
12	108
12	111
12	106
12	104
12	109
12	112
12	107
13	120
13	123
13	115
13	118
13	121
13	116
13	114
13	119
13	122
13	117
14	128
14	126
14	131
14	125
14	129
14	132
14	127
14	124
14	130
14	133
15	135
15	139
15	142
15	137
15	134
15	140
15	143
15	136
15	138
15	141
16	152
16	147
16	144
16	150
16	153
16	146
16	148
16	151
16	145
16	149
17	160
17	156
17	158
17	161
17	155
17	159
17	68
17	162
17	157
17	154
18	168
18	166
18	171
18	163
18	165
18	169
18	170
18	167
18	172
18	164
19	181
19	176
19	179
19	108
19	175
19	177
19	173
19	180
19	174
19	178
20	189
20	183
20	191
20	187
20	190
20	185
20	182
20	188
20	184
20	186
21	197
21	200
21	195
21	192
21	198
21	201
21	194
21	196
21	199
21	193
22	205
22	202
22	208
22	204
22	211
22	206
22	209
22	203
22	207
22	210
23	218
23	221
23	213
23	216
23	219
23	214
23	212
23	217
23	220
23	215
24	226
24	229
24	223
24	227
24	224
24	230
24	225
24	222
24	228
24	231
25	233
25	237
25	235
25	232
25	238
25	234
25	236
26	181
26	242
26	239
26	245
26	241
26	243
26	246
26	240
26	244
26	247
27	255
27	250
27	252
27	253
27	256
27	251
27	248
27	254
27	257
27	249
28	263
28	266
28	261
28	264
28	267
28	262
28	258
28	259
28	265
28	260
29	271
29	268
29	274
29	277
29	270
29	272
29	275
29	269
29	273
29	276
30	280
30	287
30	282
30	285
30	279
30	283
30	286
30	281
30	278
30	284
31	295
31	289
31	293
31	8
31	296
31	291
31	288
31	294
31	290
31	292
32	297
32	303
32	299
32	301
32	304
32	298
32	302
32	300
33	305
33	311
33	314
33	307
33	309
33	312
33	306
33	310
33	313
33	308
34	321
34	316
34	319
34	322
34	317
34	315
34	180
34	320
34	323
34	318
35	329
35	332
35	327
35	324
35	330
35	333
35	326
35	328
35	331
35	325
36	342
36	334
36	337
36	336
36	340
36	343
36	338
36	335
36	341
36	339
37	350
37	346
37	353
37	348
37	351
37	345
37	349
37	352
37	347
37	344
38	358
38	361
38	355
38	359
38	362
38	357
38	363
38	360
38	354
38	356
39	372
39	367
39	364
39	370
39	366
39	373
39	368
39	371
39	365
39	369
40	374
40	380
40	242
40	376
40	378
40	381
40	375
40	379
40	382
40	377
41	388
41	391
41	386
41	383
41	389
41	392
41	385
41	387
41	390
41	384
42	395
42	396
42	393
42	394
43	398
43	402
43	400
43	397
43	399
43	401
44	405
44	412
44	407
44	410
44	404
44	408
44	411
44	406
44	403
44	409
45	420
45	414
45	418
45	421
45	416
45	413
45	419
45	415
45	178
45	417
46	181
46	425
46	428
46	426
46	422
46	423
46	429
46	424
46	427
46	430
47	432
47	436
47	431
47	439
47	434
47	437
47	440
47	435
47	433
47	438
48	449
48	444
48	441
48	447
48	450
48	443
48	445
48	448
48	442
48	446
49	451
49	452
49	454
49	453
51	128
51	456
51	124
51	131
51	125
51	455
51	132
51	127
51	457
51	126
52	465
52	459
52	463
52	466
52	461
52	458
52	464
52	467
52	460
52	462
53	473
53	476
53	471
53	468
53	474
53	477
53	470
53	472
53	475
53	469
54	481
54	478
54	484
54	480
54	482
54	422
54	485
54	479
54	483
54	486
55	487
55	488
56	497
56	492
56	489
56	495
56	491
56	493
56	180
56	496
56	490
56	494
57	505
57	499
57	503
57	506
57	501
57	498
57	504
57	500
57	178
57	502
58	510
58	513
58	511
58	508
58	514
58	509
58	512
58	507
59	518
59	521
59	515
59	524
59	517
59	519
59	522
59	516
59	520
59	523
60	527
60	529
60	526
60	530
60	528
60	525
61	534
61	532
61	537
61	540
61	533
61	535
61	538
61	531
61	536
61	539
62	550
62	543
62	545
62	548
62	542
62	546
62	549
62	544
62	541
62	547
63	558
63	552
63	556
63	559
63	554
63	551
63	557
63	553
63	555
64	560
64	566
64	569
64	562
64	564
64	567
64	561
64	565
64	568
64	563
65	574
65	577
65	571
65	575
65	578
65	579
65	573
65	570
65	576
65	572
66	581
66	585
66	588
66	583
66	582
66	580
66	586
66	589
66	584
66	587
67	590
67	591
67	592
68	350
68	594
68	593
68	598
68	336
68	596
68	599
68	595
68	597
68	600
69	602
69	606
69	609
69	604
69	601
69	607
69	603
69	610
69	605
69	608
70	619
70	614
70	611
70	617
70	72
70	613
70	615
70	618
70	612
70	616
71	627
71	621
71	625
71	628
71	622
71	623
71	620
71	626
71	629
71	624
72	635
72	217
72	631
72	633
72	175
72	630
72	636
72	632
72	634
72	231
73	637
73	643
73	642
73	639
73	641
73	644
73	165
73	638
73	379
73	640
74	645
74	651
74	478
74	647
74	649
74	652
74	646
74	650
74	653
74	648
75	659
75	505
75	662
75	657
75	654
75	660
75	656
75	658
75	661
75	655
76	667
76	670
76	664
76	668
76	671
76	203
76	666
76	663
76	669
76	665
77	680
77	675
77	672
77	678
77	674
77	676
77	681
77	673
77	679
77	677
78	688
78	691
78	684
78	686
78	682
78	689
78	683
78	687
78	690
78	685
79	696
79	701
79	699
79	693
79	697
79	700
79	695
79	692
79	698
79	694
80	703
80	707
80	709
80	710
80	705
80	702
80	708
80	704
80	706
80	640
81	720
81	713
81	715
81	718
81	712
81	716
81	719
81	714
81	711
81	717
83	730
83	722
83	725
83	721
83	728
83	723
83	726
83	729
83	724
83	727
84	738
84	250
84	505
84	732
84	736
84	734
84	731
84	737
84	733
84	735
85	746
85	740
85	744
85	747
85	742
85	739
85	745
85	748
85	741
85	743
86	754
86	757
86	752
86	749
86	755
86	758
86	751
86	753
86	756
86	750
87	759
87	762
87	761
87	765
87	763
87	760
87	764
88	768
88	770
88	773
88	767
88	771
88	774
88	354
88	769
88	772
88	766
89	783
89	778
89	775
89	781
89	777
89	779
89	702
89	782
89	776
89	780
90	791
90	785
90	786
90	789
90	792
90	787
90	784
90	790
90	793
90	788
91	799
91	797
91	794
91	800
91	796
91	798
91	801
91	795
92	804
92	802
92	803
92	805
93	808
93	810
93	813
93	807
93	811
93	814
93	634
93	809
93	806
93	812
94	823
94	818
94	815
94	821
94	817
94	824
94	819
94	822
94	816
94	820
95	827
95	829
95	826
95	830
95	828
95	825
96	839
96	834
96	831
96	837
96	833
96	835
96	838
96	760
96	832
96	836
97	847
97	841
97	845
97	843
97	848
97	849
97	840
97	846
97	842
97	844
98	851
98	855
98	858
98	853
98	856
98	365
98	852
98	854
98	850
98	857
99	868
99	861
99	863
99	866
99	860
99	864
99	867
99	862
99	859
99	865
\.


--
-- Data for Name: movie_genre; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.movie_genre (movie_id, genre_id) FROM stdin;
1	1
1	2
2	1
2	4
2	3
3	6
3	3
3	5
4	1
4	7
4	3
5	6
5	3
5	5
6	8
6	9
6	3
7	11
7	4
7	3
7	10
8	10
8	2
8	3
8	12
9	8
9	2
9	3
10	13
10	3
11	13
11	3
11	10
12	14
12	7
13	7
13	15
13	3
14	10
14	4
14	3
14	12
15	1
15	2
15	3
16	11
16	8
16	4
16	1
17	8
17	15
17	6
18	1
18	3
18	4
19	1
19	4
20	8
20	7
21	6
21	4
21	3
22	1
22	2
22	7
23	3
23	12
23	10
23	8
23	16
24	2
24	3
24	6
25	7
26	10
26	11
26	12
27	9
27	2
27	3
28	7
29	8
30	14
30	7
31	8
31	3
32	3
33	9
33	2
33	3
34	8
34	9
34	17
35	1
35	2
35	7
36	8
36	9
36	3
37	1
37	4
37	3
38	8
38	15
38	11
39	8
39	11
39	10
40	2
40	4
40	3
41	7
42	1
42	6
42	8
43	6
44	6
44	3
45	6
45	3
46	12
46	8
46	9
46	11
46	4
47	14
47	9
47	3
47	8
48	8
48	15
49	15
49	6
50	1
50	4
50	12
51	10
51	4
51	12
52	7
53	7
54	3
54	10
54	8
54	11
54	4
55	15
56	15
56	6
57	8
57	2
57	3
58	2
58	7
58	6
59	8
59	4
60	15
60	6
61	15
61	6
61	3
61	12
61	10
62	3
62	10
63	1
63	2
63	7
64	2
64	7
64	6
65	7
66	7
67	12
68	9
68	2
68	3
69	7
69	4
69	3
69	10
70	1
70	3
70	12
71	2
71	7
72	8
72	9
72	3
73	2
73	3
74	8
74	4
74	11
74	12
75	8
75	12
76	7
76	2
76	3
77	15
77	6
78	6
78	5
79	1
79	2
79	3
80	14
80	2
80	9
81	8
81	2
81	3
82	9
82	18
83	7
84	11
84	1
84	3
84	8
85	1
85	6
85	4
86	12
86	10
86	8
86	11
86	4
87	1
87	2
87	6
88	8
88	11
88	1
88	12
89	11
89	8
89	4
90	1
90	2
90	15
91	14
91	15
91	2
92	6
92	15
93	14
93	2
93	7
94	6
94	3
95	15
95	6
96	1
96	3
96	8
97	8
97	4
97	11
97	12
98	14
98	2
98	7
98	6
99	1
99	2
99	3
99	12
\.


--
-- Data for Name: movie_genres; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.movie_genres (movie_id, genre_id) FROM stdin;
\.


--
-- Data for Name: movie_reviews; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.movie_reviews (review_id, user_id, movie_id, review_text, rating, created_at, sentiment, sentiment_score, sentiment_details) FROM stdin;
\.


--
-- Data for Name: movies; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.movies (movie_id, tmdb_id, title, description, poster_url, trailer_youtube_id, release_year, rating, director, description_embedding) FROM stdin;
1	755898	War of the Worlds	Will Radford is a top analyst for Homeland Security who tracks potential threats through a mass surveillance program, until one day an attack by an unknown entity leads him to question whether the government is hiding something from him... and from the rest of the world.	https://image.tmdb.org/t/p/w500/yvirUYrva23IudARHn3mMGVxWqM.jpg	d9erkpdh5o0	2025	4.165	Rich Lee	\N
2	1234821	Jurassic World Rebirth	Five years after the events of Jurassic World Dominion, covert operations expert Zora Bennett is contracted to lead a skilled team on a top-secret mission to secure genetic material from the world's three most massive dinosaurs. When Zora's operation intersects with a civilian family whose boating expedition was capsized, they all find themselves stranded on an island where they come face-to-face with a sinister, shocking discovery that's been hidden from the world for decades.	https://image.tmdb.org/t/p/w500/1RICxzeoNCAO5NpcRMIgg1XT6fm.jpg	2ZhB-YO5Tnk	2025	6.377	Gareth Edwards	\N
3	1195631	William Tell	The narrative unfolds in the 14th Century, when the European nations vie for supremacy within the Holy Roman Empire. The ambitious Austrian Empire, desiring more land, invades neighbouring Switzerland, a serene and pastoral nation. Protagonist William Tell, a formerly peaceful hunter, finds himself forced to take action as his family and homeland come under threat from the oppressive Austrian King and his ruthless warlords.	https://image.tmdb.org/t/p/w500/8SdaetXSTPyQVDb5pTEPRLBSx15.jpg	dex9bWjroao	2025	6.3	Nick Hamm	\N
4	1241470	Osiris	Special Forces commandos on a mission are abducted mid-operation by a mysterious spacecraft. Upon waking aboard, they find themselves prey to a relentless alien race in a fight for survival.	https://image.tmdb.org/t/p/w500/3YtZHtXPNG5AleisgEatEfZOT2w.jpg	oqlqZWv_PO4	2025	6.4	William Kaufman	\N
5	1185528	Legends of the Condor Heroes: The Gallants	Under Genghis Khan, the Mongolian army pushes west to destroy the Jin Dynasty, setting its sights on the Song Dynasty next. Amid internal conflicts among martial arts schools, Guo Jing unites the Central Plains' warriors to defend Xiangyang, embodying courage and loyalty in the fight for the nation.	https://image.tmdb.org/t/p/w500/fUCFEGFlMIFet9ja72JDAeG1he8.jpg	uyIPBAmY1hY	2025	6.389	Tsui Hark	\N
6	1106289	The Pickup	A routine cash pickup takes a wild turn when mismatched armored truck drivers Russell and Travis are ambushed by ruthless criminals led by savvy mastermind Zoe.	https://image.tmdb.org/t/p/w500/vFWvWhfAvij8UIngg2Vf6JV95Cr.jpg	YIcga73lPFE	2025	6.537	Tim Story	\N
7	1087192	How to Train Your Dragon	On the rugged isle of Berk, where Vikings and dragons have been bitter enemies for generations, Hiccup stands apart, defying centuries of tradition when he befriends Toothless, a feared Night Fury dragon. Their unlikely bond reveals the true nature of dragons, challenging the very foundations of Viking society.	https://image.tmdb.org/t/p/w500/q5pXRYTycaeW6dEgsCrd4mYPmxM.jpg	OWEq2Pf8qpk	2025	8.023	Dean DeBlois	\N
8	1311031	Demon Slayer: Kimetsu no Yaiba Infinity Castle	The Demon Slayer Corps are drawn into the Infinity Castle, where Tanjiro, Nezuko, and the Hashira face terrifying Upper Rank demons in a desperate fight as the final battle against Muzan Kibutsuji begins.	https://image.tmdb.org/t/p/w500/aFRDH3P7TX61FVGpaLhKr6QiOC1.jpg	VCC958XvXpA	2025	7.2	Haruo Sotozaki	\N
9	1319895	Hostile Takeover	Follows Pete, a professional hitman, as he faces a group of assassins after the boss of a crime syndicate suspects disloyalty due to his attendance at Workaholics Anonymous meetings.	https://image.tmdb.org/t/p/w500/vntwlS3CAKfoLTs90GaoK6lymBC.jpg	zie6QBbTK5s	2025	7	Michael Hamilton-Wright	\N
10	1285247	Murder Company	In the midst of the D-Day invasion, a group of US soldiers are given orders to smuggle a member of the French Resistance behind enemy lines to assassinate a high-value Nazi target.	https://image.tmdb.org/t/p/w500/eUjzUUFm1dEUR6U4r0C6s9L2FEd.jpg	NKIAEVuLETI	2024	5.6	Shane Dax Taylor	\N
11	1155281	Creation of the Gods II: Demon Force	Taishi Wen Zhong led the army of Shang Dynasty including Deng Chanyu and four generals of the Mo Family to Xiqi. With the help of Kunlun immortals such as Jiang Ziya, Ji Fa led the army and civilians of Xiqi to defend their homeland.	https://image.tmdb.org/t/p/w500/dfUCs5HNtGu4fofh83uiE2Qcy3v.jpg	GR1LszelGoU	2025	6.333	Wuershan	\N
12	1078605	Weapons	When all but one child from the same class mysteriously vanish on the same night at exactly the same time, a community is left questioning who or what is behind their disappearance.	https://image.tmdb.org/t/p/w500/cpf7vsRZ0MYRQcnLWteD5jK9ymT.jpg	QKHySfXqN0I	2025	7.7	Zach Cregger	\N
13	986206	Night Carnage	A blogger who is also a werewolf meets a dashing playboy with a dark secret of his own. Starring Logan Andrews and Christian Howard.	https://image.tmdb.org/t/p/w500/w0wjPQKhlqisSbylf1sWZiNyc2h.jpg	QgT_a2ilPMQ	2025	5.816	Thomas J. Churchill	\N
14	980477	Ne Zha 2	After a catastrophic event leaves their bodies destroyed, Ne Zha and Ao Bing are granted a fragile second chance at life. As tensions rise between the dragon clans and celestial forces, the two must undergo a series of perilous trials that will test their bond, challenge their identities, and decide the fate of both mortals and immortals.	https://image.tmdb.org/t/p/w500/cb5NyNrqiCNNoDkA8FfxHAtypdG.jpg	ETlOSBR92Fs	2025	7.99	Yang Yu	\N
15	1071585	M3GAN 2.0	After the underlying tech for M3GAN is stolen and misused by a powerful defense contractor to create a military-grade weapon known as Amelia, M3GAN's creator Gemma realizes that the only option is to resurrect M3GAN and give her a few upgrades, making her faster, stronger, and more lethal.	https://image.tmdb.org/t/p/w500/4a63rQqIDTrYNdcnTXdPsQyxVLo.jpg	1FeiTZMtwLA	2025	7.591	Gerard Johnstone	\N
16	552524	Lilo & Stitch	The wildly funny and touching story of a lonely Hawaiian girl and the fugitive alien who helps to mend her broken family.	https://image.tmdb.org/t/p/w500/tUae3mefrDVTgm5mRzqWnZK6fOP.jpg	VWqJifMMgZE	2025	7.319	Dean Fleischer Camp	\N
17	1307078	My Oxford Year	An ambitious American fulfilling her dream of studying at Oxford falls for a charming Brit hiding a secret that may upend her perfectly planned life.	https://image.tmdb.org/t/p/w500/jrhXbIOFingzdLjkccjg9vZnqIp.jpg	EKQPCiUSRAo	2025	7.225	Iain Morris	\N
18	1061474	Superman	Superman, a journalist in Metropolis, embarks on a journey to reconcile his Kryptonian heritage with his human upbringing as Clark Kent.	https://image.tmdb.org/t/p/w500/ombsmhYUqR4qqOLOxAyr5V8hbyv.jpg	nZTgJy8ym34	2025	7.7	James Gunn	\N
19	617126	The Fantastic 4: First Steps	Against the vibrant backdrop of a 1960s-inspired, retro-futuristic world, Marvel's First Family is forced to balance their roles as heroes with the strength of their family bond, while defending Earth from a ravenous space god called Galactus and his enigmatic Herald, Silver Surfer.	https://image.tmdb.org/t/p/w500/x26MtUlwtWD26d0G0FXcppxCJio.jpg	b-WdRqzSJ9w	2025	7.249	Matt Shakman	\N
20	1225572	Screamboat	A late-night boat ride turns into a desperate fight for survival in New York City when a mischievous mouse becomes a monstrous reality.	https://image.tmdb.org/t/p/w500/78xGAhQaKpgq9TI08XK40Ua2bGx.jpg	TSm0EMHaUrw	2025	5.4	Steven LaMorte	\N
21	1011477	Karate Kid: Legends	After a family tragedy, kung fu prodigy Li Fong is uprooted from his home in Beijing and forced to move to New York City with his mother. When a new friend needs his help, Li enters a karate competition – but his skills alone aren't enough. Li's kung fu teacher Mr. Han enlists original Karate Kid Daniel LaRusso for help, and Li learns a new way to fight, merging their two styles into one for the ultimate martial arts showdown.	https://image.tmdb.org/t/p/w500/AEgggzRr1vZCLY86MAp93li43z.jpg	LhRXf-yEQqA	2025	7.159	Jonathan Entwistle	\N
22	1100988	28 Years Later	Twenty-eight years since the rage virus escaped a biological weapons laboratory, now, still in a ruthlessly enforced quarantine, some have found ways to exist amidst the infected. One such group lives on a small island connected to the mainland by a single, heavily-defended causeway. When one member departs on a mission into the dark heart of the mainland, he discovers secrets, wonders, and horrors that have mutated not only the infected but other survivors as well.	https://image.tmdb.org/t/p/w500/mIg1qCkVxnAlM2TK3RUF0tdEXlE.jpg	IYGG55qwQZQ	2025	6.839	Danny Boyle	\N
23	803796	KPop Demon Hunters	When K-pop superstars Rumi, Mira and Zoey aren't selling out stadiums, they're using their secret powers to protect their fans from supernatural threats.	https://image.tmdb.org/t/p/w500/22AouvwlhlXbe3nrFcjzL24bvWH.jpg	AzCAwdp1uIQ	2025	8.424	Maggie Kang	\N
24	1119878	Ice Road: Vengeance	Big rig ice road driver Mike McCann travels to Nepal to scatter his late brother’s ashes on Mt. Everest. While on a packed tour bus traversing the deadly 12,000 ft. terrain of the infamous Road to the Sky, McCann and his mountain guide encounter a group of mercenaries and must fight to save themselves, the busload of innocent travelers, and the local villagers’ homeland.	https://image.tmdb.org/t/p/w500/cQN9rZj06rXMVkk76UF1DfBAico.jpg	K6lJh9ADfbQ	2025	6.885	Jonathan Hensleigh	\N
25	1339166	Shaman	A Missionary converting an Indigenous Community in a remote Ecuadorian volcano must come to terms with her own Faith when her son is possessed by dark forces older than her own religion.	https://image.tmdb.org/t/p/w500/ltLqm9f9Ma3iCFmfXNHenzPEqda.jpg	hQITvMvJW1M	2025	5.8	Antonio Negret	\N
26	936108	Smurfs	When Papa Smurf is mysteriously taken by evil wizards, Razamel and Gargamel, Smurfette leads the Smurfs on a mission into the real world to save him. With the help of new friends, the Smurfs must discover what defines their destiny to save the universe.	https://image.tmdb.org/t/p/w500/8o6lkhL32xQJeB52IIG1us5BVey.jpg	_N7kNc4-ZUg	2025	5.8	Chris Miller	\N
27	541671	Ballerina	Taking place during the events of John Wick: Chapter 3 – Parabellum, Eve Macarro begins her training in the assassin traditions of the Ruska Roma.	https://image.tmdb.org/t/p/w500/2VUmvqsHb6cEtdfscEA6fqqVzLg.jpg	b9Rr9ygb-ac	2025	7.432	Len Wiseman	\N
28	1393382	Popeye's Revenge	The legend of Popeye haunts a group of counsellors as they intend to open a summer camp.	https://image.tmdb.org/t/p/w500/aHHCXbPjI6xHJoo5fkBNmPm2lo1.jpg	kZR31mbwYP8	2025	5.355	William Stead	\N
29	1263256	Happy Gilmore 2	Happy Gilmore isn't done with golf — not by a long shot. Since his retirement after his first Tour Championship win, Gilmore returns to finance his daughter's ballet classes.	https://image.tmdb.org/t/p/w500/ynT06XivgBDkg7AtbDbX1dJeBGY.jpg	YKzRPFvky9Y	2025	6.734	Kyle Newacheck	\N
30	574475	Final Destination Bloodlines	Plagued by a violent recurring nightmare, college student Stefanie heads home to track down the one person who might be able to break the cycle and save her family from the grisly demise that inevitably awaits them all.	https://image.tmdb.org/t/p/w500/6WxhEvFsauuACfv8HyoVX6mZKFj.jpg	xitSoRbHJ50	2025	7.163	Adam B. Stein	\N
68	1197306	A Working Man	Levon Cade left behind a decorated military career in the black ops to live a simple life working construction. But when his boss's daughter, who is like family to him, is taken by human traffickers, his search to bring her home uncovers a world of corruption far greater than he ever could have imagined.	https://image.tmdb.org/t/p/w500/6FRFIogh3zFnVWn7Z6zcYnIbRcX.jpg	mdfrG2cLK58	2025	6.716	David Ayer	\N
31	1124619	Bride Hard	Sam is a secret agent whose toughest mission to date is pleasing her bride-to-be best friend at a lavish destination wedding. When a team of mercenaries crashes the party and takes the guests hostage, Sam is thrown into a fight unlike any before — one where she can’t risk blowing her cover or ruining the big day. As she takes on the bad guys in a high-stakes battle disguised as a fairy-tale affair, she realizes the real threat might be closer than she thinks.	https://image.tmdb.org/t/p/w500/3mExdWLSxAiUCb4NMcYmxSkO7n4.jpg	q0v62aE6YRs	2025	5.699	Simon West	\N
32	812455	Victoria	Victoria is a woman betrayed, now on a mission for revenge and destroying anything that gets in her way.	https://image.tmdb.org/t/p/w500/aOSTW7ZitFAff06mZVXUnktejHY.jpg	MPrQlYnzNaw	2021	8.5	Juan C. Bofill	\N
33	715253	Phantom	In 1933, when Korea was under Japanese occupation, five people in Gyeongseong are suspected to be "Phantom" spies of the anti-Japanese organization.	https://image.tmdb.org/t/p/w500/n1rxZ4wovf7BYhLNwCqde8I3I2N.jpg	gAkyPwk1_Pk	2023	6.914	Lee Hae-young	\N
34	648878	Eddington	In May of 2020, a standoff between a small-town sheriff and mayor sparks a powder keg as neighbor is pitted against neighbor in Eddington, New Mexico.	https://image.tmdb.org/t/p/w500/3owF0w0pSqd3TALVWrEBuRA8N6E.jpg	ytyBfsqN3eI	2025	6.726	Ari Aster	\N
35	1188423	Site	After a terrifying encounter at an abandoned government test site, a small town family man begins seeing haunting visions of a past that threatens to destroy his present.	https://image.tmdb.org/t/p/w500/2qwhtWSKXDPZXVGoH0nw1uEbOcS.jpg	gvtcNsE6oZk	2025	5.9	Jason Eric Perlman	\N
36	1181540	Guns Up	When a job goes horribly wrong, an ex-cop and family man who moonlights as a mob henchman has one night to get his family out of the city.	https://image.tmdb.org/t/p/w500/3RokBWEkQqJRZEVP3DPwGm5MYh6.jpg	em64F7k27ws	2025	6.826	Edward Drake	\N
37	986056	Thunderbolts*	After finding themselves ensnared in a death trap, seven disillusioned castoffs must embark on a dangerous mission that will force them to confront the darkest corners of their pasts.	https://image.tmdb.org/t/p/w500/hqcexYHbiTBfDIdDWxrxPtVndBX.jpg	7rs_HhSA7XY	2025	7.396	Jake Schreier	\N
38	13499	Yours, Mine & Ours	Admiral Frank Beardsley returns to New London to run the Coast Guard Academy, his last stop before a probable promotion to head the Guard. A widower with eight children, he runs a loving but tight ship, with charts and salutes. The kids long for a permanent home. Helen North is a free spirit, a designer whose ten children live in loving chaos, with occasional group hugs. Helen and Frank, high school sweethearts, reconnect at a reunion, and it's love at first re-sighting. They marry on the spot. Then the problems start as two sets of kids, the free spirits and the disciplined preppies, must live together. The warring factions agree to work together to end the marriage.	https://image.tmdb.org/t/p/w500/1SfsoUYXRRrfL31br8q4DlTYvKK.jpg	Ct37x6Fhbx0	2005	6.2	Raja Gosnell	\N
39	1125257	Freakier Friday	Years after Tess and Anna endured an identity crisis, Anna now has a daughter of her own and a soon-to-be stepdaughter. As they navigate the myriad challenges that come when two families merge, Tess and Anna discover lightning might indeed strike twice.	https://image.tmdb.org/t/p/w500/9wV65OmsjLAqBfDnYTkMPutXH8j.jpg	IyJzhtJEtoU	2025	7	Nisha Ganatra	\N
40	575265	Mission: Impossible - The Final Reckoning	Ethan Hunt and team continue their search for the terrifying AI known as the Entity — which has infiltrated intelligence networks all over the globe — with the world's governments and a mysterious ghost from Hunt's past on their trail. Joined by new allies and armed with the means to shut the Entity down for good, Hunt is in a race against time to prevent the world as we know it from changing forever.	https://image.tmdb.org/t/p/w500/z53D72EAOxGRqdr7KXXWp9dJiDe.jpg	G1VBfMCZVkw	2025	7.2	Christopher McQuarrie	\N
41	1452176	Abraham's Boys	Max and Rudy Van Helsing have spent their lives under the strict and overprotective rule of their father, Abraham. Unaware of his dark past, they struggle to understand his paranoia and increasingly erratic behavior. But when they begin to uncover the violent truths behind their father’s history with Dracula, their world unravels, forcing them to confront the terrifying legacy they were never meant to inherit.	https://image.tmdb.org/t/p/w500/e10AbPwcJk5b7ja3MQUVr5wHEeq.jpg	-2BJrCzvEZQ	2025	5.091	Natasha Kermani	\N
42	1365103	Marriage Unplugged	Unhappy in their marriage, Suzanna and Andrew buy a male sex robot called James, who consequently uncovers the deep fractures in their relationship.	https://image.tmdb.org/t/p/w500/3H99Wl52sBPRqXZ3LJjgODOLfwX.jpg	82Xt-o8ZNy8	2024	7	Florine Nüesch	\N
43	1280461	Dirty Ice Cream	Villagers are experiencing an extreme heat. Two hot ice cream vendors come to the village to sell ice cream. With electricity out, the women of the subdivision take turns having the vendors satisfy their every needs.	https://image.tmdb.org/t/p/w500/qrD5DuwYuzdwcT5MAeopA4vZfIN.jpg	0s2X00S4pLc	2024	4.857	Mervyn Brondial	\N
44	1315986	Man with No Past	Waking up in an unfamiliar city, a man with no memory must confront the mysteries of his own identity. However, his desperate search to uncover the past pits him against a powerful enemy, leading to a showdown that ultimately reveals the truth.	https://image.tmdb.org/t/p/w500/eWHvROuznSzcxBAAkzX1X0Rmzoe.jpg	Uk7uxuzPcfU	2025	6.556	James Bamford	\N
45	911430	F1	Racing legend Sonny Hayes is coaxed out of retirement to lead a struggling Formula 1 team—and mentor a young hotshot driver—while chasing one more chance at glory.	https://image.tmdb.org/t/p/w500/9JePWGvgg1t4BOojyZEVQdOWjXO.jpg	ge_ABjtYx88	2025	7.6	Joseph Kosinski	\N
46	1175942	The Bad Guys 2	The now-reformed Bad Guys are trying (very, very hard) to be good, but instead find themselves hijacked into a high-stakes, globe-trotting heist, masterminded by a new team of criminals they never saw coming: The Bad Girls.	https://image.tmdb.org/t/p/w500/26oSPnq0ct59l07QOXZKyzsiRtN.jpg	HvLHYox_Vq8	2025	7.5	Pierre Perifel	\N
47	1374534	Almost Cops	When an overeager community officer and a reckless ex-detective are forced to team up, plenty of chaos ensues on the streets of Rotterdam.	https://image.tmdb.org/t/p/w500/7bcndiaTgu1Kj5a6qyCmsWYdtI.jpg	QsMBhTskZC8	2025	5.873	Gonzalo Fernandez Carmona	\N
48	1403735	Laila	Sonu Model, a renowned beautician from the old city, is forced to disguise himself as Laila, leading to a series of comedic, romantic, and action-packed events. Chaos ensues in this hilarious laugh riot	https://image.tmdb.org/t/p/w500/l4gsNxFPGpzbq0D6QK1a8vO1lBz.jpg	FyhFBHpTh6Y	2025	5.8	Ram Narayan	\N
49	715287	Stepmom's Desire	Sang-jin, who was envious of her neighbor after getting a beautiful wife, Ask your wife's friend Gian to take over the son's extracurricular teacher, Sang-jin, who left work early, accidentally sees Gian's shower. A man who wants to have sex with his son's tutor, And a son who wants to have a good time with a young stepmom, Ji-an and Jin-hee, who want money, are disappointed with her husband, and Bin-jin gives her body to a young son.	https://image.tmdb.org/t/p/w500/rYC6UyML4CU4zYiZVbDMrwnGyWW.jpg	\N	2020	7.036	Lee Dong-Joon	\N
50	1135829	Un Reino Para Todos Nosotros	Fran and Serendín are brothers and live in the Gran Arrabal. They both dream of one day leaving their town and traveling to The Kingdom, a paradise on earth sheltered behind great walls.For that they will have to ride The Beast, a huge creature that merchants use to transport goods to The Kingdom. An unexpected situation complicates Fran and Serendín's plans, separating them.Sister and brother will embark on an adventure to meet again and at the same time find themselves, in a fantastic world divided by visible and invisible borders.	https://image.tmdb.org/t/p/w500/6m6XcD6Gbfrir8BYVkta02xJoFq.jpg	\N	2023	6	Miguel Ángel Uriegas	\N
51	615453	Ne Zha	A young boy is born as the reincarnation of a demonic power, into a society that hates and fears him. Destined by prophecy to bring destruction to the world, Nezha must choose between good and evil to see if he can change his fate.	https://image.tmdb.org/t/p/w500/phM9bb6s9c60LA8qwsdk7U1N2cS.jpg	0S7_LgTiHnA	2019	7.909	Yang Yu	\N
52	1151031	Bring Her Back	Following the death of their father, a brother and sister are introduced to their new sibling by their foster mother, only to learn that she has a terrifying secret.	https://image.tmdb.org/t/p/w500/tObSf1VzzHt9xB0csanFtb3DRjf.jpg	1I15ttCedfY	2025	7.441	Michael Philippou	\N
53	1353328	Hook	Driven by a hallucinogenic drug and a thirst for revenge, James Hook murders John Darling and loses his hand to Peter Pan. Eighteen years later, Wendy, now married to Peter, has a daughter, Lily. Lily discovers Hook is her biological father, leading her to a remote birthday retreat. Hook escapes prison and embarks on a killing spree, targeting Lily and her friends at the manor.	https://image.tmdb.org/t/p/w500/uMCGeXaiCHQNBgh7em4Gaf73e0i.jpg	6v8vrckcqQU	2025	5.8	Andrea M. Catinella	\N
54	950387	A Minecraft Movie	Four misfits find themselves struggling with ordinary problems when they are suddenly pulled through a mysterious portal into the Overworld: a bizarre, cubic wonderland that thrives on imagination. To get back home, they'll have to master this world while embarking on a magical quest with an unexpected, expert crafter, Steve.	https://image.tmdb.org/t/p/w500/yFHHfHcUgGAxziP1C3lLt0q2T4s.jpg	aSh_L6bvaCQ	2025	6.4	Jared Hess	\N
55	259872	Skin. Like. Sun.	Real-life young couple Wim and Floor spend an afternoon in the sunwashed rooms of a crumbling home in Belgium. In a unique twist, this artistic erotic documentary is edited in nearly real-time. In the slowness, we get the build, the sweetness, and the sexiness. Forget about fingersnapping fast editing. Slow is where it’s at.	https://image.tmdb.org/t/p/w500/uCkANtG6ezb7hjRKVudY3PUcbvn.jpg	\N	2009	5.976	Jennifer Lyon Bell	\N
56	1136867	Materialists	A young, ambitious New York City matchmaker finds herself torn between the perfect match and her imperfect ex.	https://image.tmdb.org/t/p/w500/eDo0pNruy0Qgj6BdTyHIR4cxHY8.jpg	9gjeXsTsxqY	2025	6.69	Celine Song	\N
57	749170	Heads of State	The UK Prime Minister and US President have a public rivalry that risks their countries' alliance. But when they become targets of a powerful enemy, they're forced to rely on each other as they go on a wild, multinational run. Allied with Noel, a brilliant MI6 agent, they must find a way to thwart a conspiracy that threatens the free world.	https://image.tmdb.org/t/p/w500/lVgE5oLzf7ABmzyASEVcjYyHI41.jpg	f70LlXPC7VI	2025	6.944	Ilya Naishuller	\N
58	1236471	Everyone Is Going to Die	On his daughter's birthday, a wealthy father's reconciliation attempt is hijacked by two female burglars. A shakedown evolves into a lethal cat-and-mouse as hidden motives emerge, culminating in a life-altering revelation.	https://image.tmdb.org/t/p/w500/EgTrSbVPLFesQySBsEpGrrj7gn.jpg	VS_yIgqTsaw	2025	5.6	Craig Tuohy	\N
59	1152798	Game On	Issam has one dream: to become a pro gamer. When his grades start to fail again, his mother has only one solution: she throws his computer in the trash, and his world collapses. What Issam doesn't know is that at that very moment, the real world is about to collapse as well. Malicious AI has taken over the newly opened arcade and brought the gaming world into the real world. Less than a few hours later, the BIVD (Supernatural Intelligence and Security Service) arrives at his door. Issam, along with the top eight gamers in the world, including his idol, Ripvis, must battle through five real-life game levels to defeat the AI. Will they be able to combine their skills and save the world?	https://image.tmdb.org/t/p/w500/drmtSE6kmhZpqaoU2zgbEra76D8.jpg	\N	2024	5	Roy Poortmans	\N
60	611251	Jokōsei torio: seikan shiken	Three high school girls. One is experienced, one has fantasies and one is curious. What more will they learn before graduation?	https://image.tmdb.org/t/p/w500/9GSLrU0aoR6Pi2FQ0ttXV2thSxJ.jpg	\N	1977	8	Nobuaki Shirai	\N
61	390635	Fate/stay night: Heaven's Feel III. Spring Song	As Sakura drowns in the murky darkness of the sins she has committed, Shirou's vow to protect her at all costs leads him into a raging battle to put an end to the Holy Grail War. Will Shirou's wish reach Sakura even as he challenges fate itself in a desperate battle against the rising tide?	https://image.tmdb.org/t/p/w500/hIK5kEdFwOHnHTa06ntTVSfG9im.jpg	GTA20VJeyYk	2020	7.754	Tomonori Sudo	\N
62	846422	The Old Guard 2	Andy and her team of immortal warriors fight with renewed purpose as they face a powerful new foe threatening their mission to protect humanity.	https://image.tmdb.org/t/p/w500/wqfu3bPLJaEWJVk3QOm0rKhxf1A.jpg	lyivgZ074PY	2025	6.013	Victoria Mahoney	\N
63	1040229	T.I.M.	Prosthetics scientist Abi and her adulterous husband Paul adjust to life outside the city as Abi begins working for high-tech company Integrate, developing a humanoid AI - T.I.M.	https://image.tmdb.org/t/p/w500/aGLElgUFzjhvHsbDQ1Ae0d5kaWu.jpg	X61ztmpSdGQ	2023	5.7	Spencer Brown	\N
64	1278950	The Ritual	Two priests, one in crisis with his faith and the other confronting a turbulent past, must overcome their differences to perform a risky exorcism.	https://image.tmdb.org/t/p/w500/uubL8yvtEBjz3V7DFQHjCuSQO8w.jpg	Y8zUTpO3JAo	2025	5.847	David Midell	\N
65	1242011	Together	With a move to the countryside already testing the limits of a couple's relationship, a supernatural encounter begins an extreme transformation of their love, their lives, and their flesh.	https://image.tmdb.org/t/p/w500/inliWt3ukcpKDGPpEe2lRDLwK2r.jpg	9bqIwMH3En8	2025	7.4	Michael Shanks	\N
66	1227003	Shadow of God	While performing an unauthorized exorcism on his father, an elite exorcist suspects the entity he's doing battle with might be a holy being – perhaps even God.	https://image.tmdb.org/t/p/w500/vi6LF8rTdU4DeYrXTtUBqG9gFnX.jpg	-DCVuwGUtcY	2025	5.5	Michael Peterson	\N
67	846817	Night	Night has to trick the mother of the missing child into sleeping to save her soul.	https://image.tmdb.org/t/p/w500/wtNHVaiEWwc05Iwzu1gravgvtDo.jpg	\N	2024	10	Ahmad Saleh	\N
69	1058537	Angels Fallen: Warriors of Peace	When an Iraq War veteran receives a calling from a higher power, he embarks on a mission to stop a fallen angel from raising an army of the dead to take over the world.	https://image.tmdb.org/t/p/w500/dKdKUSGQ9E0G73WPr9xIHrofpkT.jpg	hj0CtX8YevI	2024	5.9	Ali Zamani	\N
70	1326106	Kaiju No. 8: Mission Recon	In a Kaiju-filled Japan, Kafka Hibino works in monster disposal. After reuniting with his childhood friend Mina Ashiro, a rising star in the anti-Kaiju Defense Force, he decides to pursue his abandoned dream of joining the Force, when he suddenly transforms into the powerful "Kaiju No. 8." An action-packed recap of the first season of Kaiju No. 8 and a new original episode, Hoshina's Day Off.	https://image.tmdb.org/t/p/w500/1aEfyTWUK8ZBk4aw7Ck0qEoF8PW.jpg	lIOzHtmC6r0	2025	7.9	Shigeyuki Miya	\N
71	1285965	Dangerous Animals	A savvy and free-spirited surfer is abducted by a shark-obsessed serial killer. Held captive on his boat, she must figure out how to escape before he carries out a ritualistic feeding to the sharks below.	https://image.tmdb.org/t/p/w500/9tk3Si960hg4E49eMt81dS7Qe9Z.jpg	WR2btzjmmuc	2025	6.51	Sean Byrne	\N
72	1035259	The Naked Gun	Only one man has the particular set of skills... to lead Police Squad and save the world: Lt. Frank Drebin Jr.	https://image.tmdb.org/t/p/w500/rmwQ8GsdQ1M3LtemNWLErle2nBU.jpg	uLguU7WLreA	2025	6.9	Akiva Schaffer	\N
73	1087891	The Amateur	After his life is turned upside down when his wife is killed in a London terrorist attack, a brilliant but introverted CIA decoder takes matters into his own hands when his supervisors refuse to take action.	https://image.tmdb.org/t/p/w500/SNEoUInCa5fAgwuEBMIMBGvkkh.jpg	DCWcK4c-F8Q	2025	6.993	James Hawes	\N
74	1241982	Moana 2	After receiving an unexpected call from her wayfinding ancestors, Moana journeys alongside Maui and a new crew to the far seas of Oceania and into dangerous, long-lost waters for an adventure unlike anything she's ever faced.	https://image.tmdb.org/t/p/w500/aLVkiINlIeCkcZIzb7XHzPYgO6L.jpg	JdSl4RMNtGE	2024	7.05	David G. Derrick Jr.	\N
75	537921	Fixed	After learning he's getting neutered, a dog has 24 hours to squeeze in one last balls-to-the-wall adventure with the boys.	https://image.tmdb.org/t/p/w500/udtlwWSJ45S0uQm29BvFvjPJGW0.jpg	kwczMER2yho	2025	6.78	Genndy Tartakovsky	\N
76	1233413	Sinners	Trying to leave their troubled lives behind, twin brothers return to their hometown to start again, only to discover that an even greater evil is waiting to welcome them back.	https://image.tmdb.org/t/p/w500/4CkZl1LK6a5rXBqJB2ZP77h3N5i.jpg	l2h2lC0vlX4	2025	7.5	Ryan Coogler	\N
77	1010581	My Fault	Noah must leave her city, boyfriend, and friends to move into William Leister's mansion, the flashy and wealthy husband of her mother Rafaela. As a proud and independent 17 year old, Noah resists living in a mansion surrounded by luxury. However, it is there where she meets Nick, her new stepbrother, and the clash of their strong personalities becomes evident from the very beginning.	https://image.tmdb.org/t/p/w500/w46Vw536HwNnEzOa7J24YH9DPRS.jpg	xY-qRGC6Yu0	2023	7.788	Domingo González	\N
78	1232827	The Girl with the Needle	Struggling to survive in post-WWI Copenhagen, a newly unemployed and pregnant young woman is taken in by a charismatic elder to help run an underground adoption agency. The two form an unexpected bond, until a sudden discovery changes everything.	https://image.tmdb.org/t/p/w500/2xkyx8v9G3ePxe1IcFugFQkXHzQ.jpg	NdjhUNH5v3Q	2024	7.6	Magnus von Horn	\N
79	822119	Captain America: Brave New World	After meeting with newly elected U.S. President Thaddeus Ross, Sam finds himself in the middle of an international incident. He must discover the reason behind a nefarious global plot before the true mastermind has the entire world seeing red.	https://image.tmdb.org/t/p/w500/pzIddUEMWhWzfvLI3TwxUG2wGoi.jpg	5PSzFLV-EyQ	2025	6.033	Julius Onah	\N
80	870028	The Accountant²	When an old acquaintance is murdered, Wolff is compelled to solve the case. Realizing more extreme measures are necessary, Wolff recruits his estranged and highly lethal brother, Brax, to help. In partnership with Marybeth Medina, they uncover a deadly conspiracy, becoming targets of a ruthless network of killers who will stop at nothing to keep their secrets buried.	https://image.tmdb.org/t/p/w500/fkOI1odvvyb0OBwcV0AqkQOpATj.jpg	RwXDphhQ9Tg	2025	7.157	Gavin O'Connor	\N
81	1007734	Nobody 2	Former assassin Hutch Mansell takes his family on a nostalgic vacation to a small-town theme park, only to be pulled back into violence when they clash with a corrupt operator, a crooked sheriff, and a ruthless crime boss.	https://image.tmdb.org/t/p/w500/iyxwxDZCpIm0vIORaHpmgJv2BGF.jpg	UGOvEad8qd4	2025	7.587	Timo Tjahjanto	\N
82	1513598	Stolen: Heist of the Century	Antwerp, 2003. A gang of thieves rob the impenetrable Diamond Center. Who was behind one of the world's biggest heists - and how did they pull it off?	https://image.tmdb.org/t/p/w500/aqZOJkBd3DR6ioacm136lP7BGvi.jpg	CJ_kYC14TTM	2025	7.4	Mark Lewis	\N
83	1189735	Fréwaka	Care worker Shoo, who is haunted by a personal tragedy, is sent to a remote village to care for an agoraphobic woman, who fears both her neighbours and the Na Sídhe – sinister folkloric entities she believes abducted her decades before.	https://image.tmdb.org/t/p/w500/pfLylbmY0uxQm6Sh63j6bpb7XB3.jpg	-FjzW6eFIsk	2025	7.2	Aislinn Clarke	\N
84	939243	Sonic the Hedgehog 3	Sonic, Knuckles, and Tails reunite against a powerful new adversary, Shadow, a mysterious villain with powers unlike anything they have faced before. With their abilities outmatched in every way, Team Sonic must seek out an unlikely alliance in hopes of stopping Shadow and protecting the planet.	https://image.tmdb.org/t/p/w500/d8Ryb8AunYAuycVKDp5HpdWPKgC.jpg	LH1J1EbqCaI	2024	7.677	Jeff Fowler	\N
85	157336	Interstellar	The adventures of a group of explorers who make use of a newly discovered wormhole to surpass the limitations on human space travel and conquer the vast distances involved in an interstellar voyage.	https://image.tmdb.org/t/p/w500/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg	LY19rHKAaAg	2014	8.459	Christopher Nolan	\N
86	947478	The Green Dinosaur	When the world around him is mysteriously erased, a little green dinosaur named Diplodocus must travel through the pages of a comic book and adventure through time to bring color back to his land. Alongside a wizard and two scientists, Diplo’s plans go awry as he learns that there may be a dimension to his world that he never considered.	https://image.tmdb.org/t/p/w500/9mnMMiwv20EL5weJrLZCaF8cM2u.jpg	cU5RwlN6c8k	2024	7.2	Wojtek Wawszczyk	\N
87	1280444	The Occupant	Desperate to save her sister, Abby takes a dangerous job in the remote Georgian wilderness. Stranded in the mountains after her helicopter crashes, she finds hope through John, a mysterious helper radioing from nearby. As he guides her through the harsh conditions, Abby struggles to survive, and her grip on reality falters until she is faced with an impossible choice.	https://image.tmdb.org/t/p/w500/aRWeT2UIkaWolqQ6fYeHOB1D6vA.jpg	1ekDq7HCpKA	2025	6.2	Hugo Keijzer	\N
88	519182	Despicable Me 4	Gru and Lucy and their girls—Margo, Edith and Agnes—welcome a new member to the Gru family, Gru Jr., who is intent on tormenting his dad. Gru also faces a new nemesis in Maxime Le Mal and his femme fatale girlfriend Valentina, forcing the family to go on the run.	https://image.tmdb.org/t/p/w500/wWba3TaojhK7NdycRhoQpsG0FaH.jpg	LtNYaH61dXY	2024	7.026	Chris Renaud	\N
89	1287536	Dora and the Search for Sol Dorado	Dora, Diego, and their new friends trek through the perilous dangers of the Amazonian jungle in search of the ancient and powerful treasure of Sol Dorado to keep it out of enemy hands.	https://image.tmdb.org/t/p/w500/r3d6u2n7iPoWNsSWwlJJWrDblOH.jpg	92nh9E3B0do	2025	6.8	Alberto Belli	\N
90	950396	The Gorge	Two highly trained operatives grow close from a distance after being sent to guard opposite sides of a mysterious gorge. When an evil below emerges, they must work together to survive what lies within.	https://image.tmdb.org/t/p/w500/7iMBZzVZtG0oBug4TfqDb9ZxAOa.jpg	rUSdnuOLebE	2025	7.708	Scott Derrickson	\N
91	460229	Kiss and Kill	A reckless night of indiscretion and lust leads a woman into the dark world of blackmail and murder. When revealing photos of her sexual tryst unexpectedly surface, Katy is forced to submit to whatever her tormentors desire.	https://image.tmdb.org/t/p/w500/5QdNwga65k5iCE7fsghSdBmyVld.jpg	NHibN2OsKJI	2017	5.4	Dean McKendrick	\N
92	1470086	Ligaw	A sultry woman who charms the hearts of men in a remote province. Dolores, a devoted wife to her paraplegic husband, falls for a young mountaineer. What begins as a reckless escape turns into an affair drenched in passion and secrecy.	https://image.tmdb.org/t/p/w500/yc8V3KEnhvPrzXpdYTXdTvjpOb5.jpg	EFzDoPUtweA	2025	7.5	Omar Daroca	\N
93	713364	Clown in a Cornfield	Quinn and her father have just moved to the quiet town of Kettle Springs hoping for a fresh start. Instead, she discovers a fractured community that has fallen on hard times after the treasured Baypen Corn Syrup Factory burned down. As the locals bicker amongst themselves and tensions boil over, a sinister, grinning figure emerges from the cornfields to cleanse the town of its burdens, one bloody victim at a time.	https://image.tmdb.org/t/p/w500/bghFYMUMEKK6GyTHRA7XVC8uWn6.jpg	e69AWLED77w	2025	6.305	Eli Craig	\N
94	1246369	Muromachi Burai	Set in war-torn 15th century Kyoto, on the eve of the Onin War, the movie centers on a band of outlaws led by Hyoe (Oizumi) a scoundrel whose lethal sword skills place him at the tip of the spear in a deadly uprising against the corrupt Shogunate and its army, led by former friend-turned-archrival, Doken (Tsutsumi).	https://image.tmdb.org/t/p/w500/5sb7yYbvB7IstubeGqmS8x3gV2d.jpg	\N	2025	9.2	Yu Irie	\N
95	993234	Borders of Love	After years together, Petr and Hana, partners in work and in life, share their unspoken erotic fantasies. What begins as an innocent conversation gradually turns into curious experimentation with a non-monogamous approach to their relationship. But sexual freedom tastes differently for each of them. Without resorting to exploitation, Tomasz Wiński’s feature debut considers questions that are taboo for many couples. Borders of Love explores not only various forms of intimacy but also ways of depicting it on the big screen, since, among others, the protagonists themselves film each other on their mobile phones. Appearing in the main roles are Matyáš Řezníček and Hana Vagnerová, who collaborated on the film’s story and script as well.	https://image.tmdb.org/t/p/w500/zdwRsbVA3lVDZEHrwHstNdlKoIq.jpg	upoY8ku6Xew	2022	6.136	Tomasz Wiński	\N
96	533535	Deadpool & Wolverine	A listless Wade Wilson toils away in civilian life with his days as the morally flexible mercenary, Deadpool, behind him. But when his homeworld faces an existential threat, Wade must reluctantly suit-up again with an even more reluctant Wolverine.	https://image.tmdb.org/t/p/w500/8cdWjvZQUExUUTzyp4t6EDMubfO.jpg	Idh8n5XuYIA	2024	7.584	Shawn Levy	\N
97	1022789	Inside Out 2	Teenager Riley's mind headquarters is undergoing a sudden demolition to make room for something entirely unexpected: new Emotions! Joy, Sadness, Anger, Fear and Disgust, who’ve long been running a successful operation by all accounts, aren’t sure how to feel when Anxiety shows up. And it looks like she’s not alone.	https://image.tmdb.org/t/p/w500/vpnVM9B6NMmQpWeZvzLvDESb2QY.jpg	u69y5Ie519M	2024	7.553	Kelsey Mann	\N
98	1018852	Queen of Bones	Twin siblings seek answers about their mother's death and her connection to the supernatural while living on a remote homestead with their father in 1931 Oregon.	https://image.tmdb.org/t/p/w500/qJSSytlQAQuyXdQwZdaNNE5WAu1.jpg	I6sccJ9S6Ao	2025	6	Robert Budreau	\N
99	1376434	Predator: Killer of Killers	While three of the fiercest warriors in human history—a Viking raider, a ninja in feudal Japan, and a WWII pilot—are killers in their own right, they are merely prey for their new opponent: the ultimate killer of killers.	https://image.tmdb.org/t/p/w500/2XDQa6EmFHSA37j1t0w88vpWqj9.jpg	fbddYji1F8s	2025	7.928	Dan Trachtenberg	\N
\.


--
-- Data for Name: search_history; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.search_history (id, user_id, query_text, "timestamp", results_count, results_clicked) FROM stdin;
\.


--
-- Data for Name: shared_recommendations; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.shared_recommendations (id, user_id, recipient_id, movie_id, message, created_at, viewed) FROM stdin;
\.


--
-- Data for Name: user_preferences; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.user_preferences (user_id, preferred_genres, preferred_era, preferred_directors, max_movie_length, updated_at) FROM stdin;
1	\N	\N	\N	\N	2025-08-18 10:40:10.930713+07
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (user_id, email, username, hashed_password, created_at, profile_embedding) FROM stdin;
1	admin1@gmail.com	admin	$2b$12$MlyL9ikd/dzQqGrbtW5HVe8eHHccigt1RmotmYvza.lZ4MBh.05Xe	2025-08-18 10:39:59.746564	\N
\.


--
-- Data for Name: view_history; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.view_history (id, user_id, movie_id, viewed_at, watch_duration, completed, watch_progress) FROM stdin;
\.


--
-- Data for Name: watch_later; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.watch_later (id, user_id, movie_id, added_at) FROM stdin;
\.


--
-- Name: actors_actor_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.actors_actor_id_seq', 868, true);


--
-- Name: favorites_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.favorites_id_seq', 1, false);


--
-- Name: friends_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.friends_id_seq', 1, false);


--
-- Name: genres_genre_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.genres_genre_id_seq', 18, true);


--
-- Name: movie_reviews_review_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.movie_reviews_review_id_seq', 1, false);


--
-- Name: movies_movie_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.movies_movie_id_seq', 99, true);


--
-- Name: search_history_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.search_history_id_seq', 1, false);


--
-- Name: shared_recommendations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.shared_recommendations_id_seq', 1, false);


--
-- Name: users_user_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.users_user_id_seq', 1, true);


--
-- Name: view_history_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.view_history_id_seq', 1, false);


--
-- Name: watch_later_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.watch_later_id_seq', 1, false);


--
-- Name: actors actors_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.actors
    ADD CONSTRAINT actors_pkey PRIMARY KEY (actor_id);


--
-- Name: favorites favorites_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.favorites
    ADD CONSTRAINT favorites_pkey PRIMARY KEY (id);


--
-- Name: friends friends_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.friends
    ADD CONSTRAINT friends_pkey PRIMARY KEY (id);


--
-- Name: genres genres_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.genres
    ADD CONSTRAINT genres_pkey PRIMARY KEY (genre_id);


--
-- Name: movie_genres movie_genres_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movie_genres
    ADD CONSTRAINT movie_genres_pkey PRIMARY KEY (movie_id, genre_id);


--
-- Name: movie_reviews movie_reviews_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movie_reviews
    ADD CONSTRAINT movie_reviews_pkey PRIMARY KEY (review_id);


--
-- Name: movies movies_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movies
    ADD CONSTRAINT movies_pkey PRIMARY KEY (movie_id);


--
-- Name: movies movies_tmdb_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movies
    ADD CONSTRAINT movies_tmdb_id_key UNIQUE (tmdb_id);


--
-- Name: search_history search_history_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.search_history
    ADD CONSTRAINT search_history_pkey PRIMARY KEY (id);


--
-- Name: shared_recommendations shared_recommendations_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.shared_recommendations
    ADD CONSTRAINT shared_recommendations_pkey PRIMARY KEY (id);


--
-- Name: friends unique_friendship; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.friends
    ADD CONSTRAINT unique_friendship UNIQUE (user_id, friend_id);


--
-- Name: watch_later unique_user_movie; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.watch_later
    ADD CONSTRAINT unique_user_movie UNIQUE (user_id, movie_id);


--
-- Name: favorites unique_user_movie_fav; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.favorites
    ADD CONSTRAINT unique_user_movie_fav UNIQUE (user_id, movie_id);


--
-- Name: user_preferences user_preferences_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_preferences
    ADD CONSTRAINT user_preferences_pkey PRIMARY KEY (user_id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (user_id);


--
-- Name: users users_username_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_username_key UNIQUE (username);


--
-- Name: view_history view_history_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.view_history
    ADD CONSTRAINT view_history_pkey PRIMARY KEY (id);


--
-- Name: watch_later watch_later_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.watch_later
    ADD CONSTRAINT watch_later_pkey PRIMARY KEY (id);


--
-- Name: idx_favorites_user; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_favorites_user ON public.favorites USING btree (user_id);


--
-- Name: idx_friends_friend; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_friends_friend ON public.friends USING btree (friend_id);


--
-- Name: idx_friends_user; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_friends_user ON public.friends USING btree (user_id);


--
-- Name: idx_recommendations_recipient; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_recommendations_recipient ON public.shared_recommendations USING btree (recipient_id);


--
-- Name: idx_recommendations_user; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_recommendations_user ON public.shared_recommendations USING btree (user_id);


--
-- Name: idx_users_embedding; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_users_embedding ON public.users USING ivfflat (profile_embedding public.vector_cosine_ops);


--
-- Name: idx_users_vector; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_users_vector ON public.users USING ivfflat (profile_embedding public.vector_cosine_ops);


--
-- Name: idx_watch_later_user; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_watch_later_user ON public.watch_later USING btree (user_id);


--
-- Name: ix_actors_name; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_actors_name ON public.actors USING btree (name);


--
-- Name: ix_genres_name; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_genres_name ON public.genres USING btree (name);


--
-- Name: ix_movies_movie_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_movies_movie_id ON public.movies USING btree (movie_id);


--
-- Name: ix_movies_title; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_movies_title ON public.movies USING btree (title);


--
-- Name: ix_users_email; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_users_email ON public.users USING btree (email);


--
-- Name: ix_users_user_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_users_user_id ON public.users USING btree (user_id);


--
-- Name: favorites favorites_movie_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.favorites
    ADD CONSTRAINT favorites_movie_id_fkey FOREIGN KEY (movie_id) REFERENCES public.movies(movie_id);


--
-- Name: favorites favorites_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.favorites
    ADD CONSTRAINT favorites_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(user_id);


--
-- Name: friends friends_friend_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.friends
    ADD CONSTRAINT friends_friend_id_fkey FOREIGN KEY (friend_id) REFERENCES public.users(user_id);


--
-- Name: friends friends_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.friends
    ADD CONSTRAINT friends_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(user_id);


--
-- Name: movie_actor movie_actor_actor_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movie_actor
    ADD CONSTRAINT movie_actor_actor_id_fkey FOREIGN KEY (actor_id) REFERENCES public.actors(actor_id);


--
-- Name: movie_actor movie_actor_movie_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movie_actor
    ADD CONSTRAINT movie_actor_movie_id_fkey FOREIGN KEY (movie_id) REFERENCES public.movies(movie_id);


--
-- Name: movie_genre movie_genre_genre_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movie_genre
    ADD CONSTRAINT movie_genre_genre_id_fkey FOREIGN KEY (genre_id) REFERENCES public.genres(genre_id);


--
-- Name: movie_genre movie_genre_movie_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movie_genre
    ADD CONSTRAINT movie_genre_movie_id_fkey FOREIGN KEY (movie_id) REFERENCES public.movies(movie_id);


--
-- Name: movie_genres movie_genres_genre_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movie_genres
    ADD CONSTRAINT movie_genres_genre_id_fkey FOREIGN KEY (genre_id) REFERENCES public.genres(genre_id);


--
-- Name: movie_genres movie_genres_movie_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movie_genres
    ADD CONSTRAINT movie_genres_movie_id_fkey FOREIGN KEY (movie_id) REFERENCES public.movies(movie_id);


--
-- Name: movie_reviews movie_reviews_movie_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movie_reviews
    ADD CONSTRAINT movie_reviews_movie_id_fkey FOREIGN KEY (movie_id) REFERENCES public.movies(movie_id);


--
-- Name: movie_reviews movie_reviews_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movie_reviews
    ADD CONSTRAINT movie_reviews_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(user_id);


--
-- Name: search_history search_history_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.search_history
    ADD CONSTRAINT search_history_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(user_id);


--
-- Name: shared_recommendations shared_recommendations_movie_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.shared_recommendations
    ADD CONSTRAINT shared_recommendations_movie_id_fkey FOREIGN KEY (movie_id) REFERENCES public.movies(movie_id);


--
-- Name: shared_recommendations shared_recommendations_recipient_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.shared_recommendations
    ADD CONSTRAINT shared_recommendations_recipient_id_fkey FOREIGN KEY (recipient_id) REFERENCES public.users(user_id);


--
-- Name: shared_recommendations shared_recommendations_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.shared_recommendations
    ADD CONSTRAINT shared_recommendations_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(user_id);


--
-- Name: user_preferences user_preferences_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_preferences
    ADD CONSTRAINT user_preferences_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(user_id);


--
-- Name: view_history view_history_movie_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.view_history
    ADD CONSTRAINT view_history_movie_id_fkey FOREIGN KEY (movie_id) REFERENCES public.movies(movie_id);


--
-- Name: view_history view_history_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.view_history
    ADD CONSTRAINT view_history_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(user_id);


--
-- Name: watch_later watch_later_movie_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.watch_later
    ADD CONSTRAINT watch_later_movie_id_fkey FOREIGN KEY (movie_id) REFERENCES public.movies(movie_id);


--
-- Name: watch_later watch_later_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.watch_later
    ADD CONSTRAINT watch_later_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(user_id);


--
-- PostgreSQL database dump complete
--

