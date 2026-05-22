--
-- PostgreSQL database dump
--

\restrict suDpjkF3GdmOSd9Ccz7fCFGnidXd3giU46jYsHZ7WjY6ZI4cUiDIlIJkxsJOUE4

-- Dumped from database version 16.13 (Ubuntu 16.13-0ubuntu0.24.04.1)
-- Dumped by pg_dump version 16.13 (Ubuntu 16.13-0ubuntu0.24.04.1)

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
-- Name: public; Type: SCHEMA; Schema: -; Owner: rhoone
--

-- *not* creating schema, since initdb creates it


ALTER SCHEMA public OWNER TO rhoone;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: animals; Type: TABLE; Schema: public; Owner: rhoone
--

CREATE TABLE public.animals (
    id integer NOT NULL,
    name text,
    age integer
);


ALTER TABLE public.animals OWNER TO rhoone;

--
-- Name: animals_id_seq; Type: SEQUENCE; Schema: public; Owner: rhoone
--

CREATE SEQUENCE public.animals_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.animals_id_seq OWNER TO rhoone;

--
-- Name: animals_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: rhoone
--

ALTER SEQUENCE public.animals_id_seq OWNED BY public.animals.id;


--
-- Name: kids; Type: TABLE; Schema: public; Owner: rhoone
--

CREATE TABLE public.kids (
    id integer NOT NULL,
    name text,
    age integer
);


ALTER TABLE public.kids OWNER TO rhoone;

--
-- Name: kids_id_seq; Type: SEQUENCE; Schema: public; Owner: rhoone
--

CREATE SEQUENCE public.kids_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.kids_id_seq OWNER TO rhoone;

--
-- Name: kids_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: rhoone
--

ALTER SEQUENCE public.kids_id_seq OWNED BY public.kids.id;


--
-- Name: prof; Type: TABLE; Schema: public; Owner: rhoone
--

CREATE TABLE public.prof (
    id integer NOT NULL,
    name text,
    age integer
);


ALTER TABLE public.prof OWNER TO rhoone;

--
-- Name: prof_id_seq; Type: SEQUENCE; Schema: public; Owner: rhoone
--

CREATE SEQUENCE public.prof_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.prof_id_seq OWNER TO rhoone;

--
-- Name: prof_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: rhoone
--

ALTER SEQUENCE public.prof_id_seq OWNED BY public.prof.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: rhoone
--

CREATE TABLE public.users (
    id integer NOT NULL,
    name text,
    age integer
);


ALTER TABLE public.users OWNER TO rhoone;

--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: rhoone
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_id_seq OWNER TO rhoone;

--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: rhoone
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: animals id; Type: DEFAULT; Schema: public; Owner: rhoone
--

ALTER TABLE ONLY public.animals ALTER COLUMN id SET DEFAULT nextval('public.animals_id_seq'::regclass);


--
-- Name: kids id; Type: DEFAULT; Schema: public; Owner: rhoone
--

ALTER TABLE ONLY public.kids ALTER COLUMN id SET DEFAULT nextval('public.kids_id_seq'::regclass);


--
-- Name: prof id; Type: DEFAULT; Schema: public; Owner: rhoone
--

ALTER TABLE ONLY public.prof ALTER COLUMN id SET DEFAULT nextval('public.prof_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: rhoone
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Data for Name: animals; Type: TABLE DATA; Schema: public; Owner: rhoone
--

COPY public.animals (id, name, age) FROM stdin;
1	Lion	81
\.


--
-- Data for Name: kids; Type: TABLE DATA; Schema: public; Owner: rhoone
--

COPY public.kids (id, name, age) FROM stdin;
1	John	25
2	Honoré	8
\.


--
-- Data for Name: prof; Type: TABLE DATA; Schema: public; Owner: rhoone
--

COPY public.prof (id, name, age) FROM stdin;
1	Math	41
2	Français	81
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: rhoone
--

COPY public.users (id, name, age) FROM stdin;
1	Honoré	8
\.


--
-- Name: animals_id_seq; Type: SEQUENCE SET; Schema: public; Owner: rhoone
--

SELECT pg_catalog.setval('public.animals_id_seq', 1, true);


--
-- Name: kids_id_seq; Type: SEQUENCE SET; Schema: public; Owner: rhoone
--

SELECT pg_catalog.setval('public.kids_id_seq', 2, true);


--
-- Name: prof_id_seq; Type: SEQUENCE SET; Schema: public; Owner: rhoone
--

SELECT pg_catalog.setval('public.prof_id_seq', 2, true);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: rhoone
--

SELECT pg_catalog.setval('public.users_id_seq', 1, true);


--
-- Name: animals animals_pkey; Type: CONSTRAINT; Schema: public; Owner: rhoone
--

ALTER TABLE ONLY public.animals
    ADD CONSTRAINT animals_pkey PRIMARY KEY (id);


--
-- Name: kids kids_pkey; Type: CONSTRAINT; Schema: public; Owner: rhoone
--

ALTER TABLE ONLY public.kids
    ADD CONSTRAINT kids_pkey PRIMARY KEY (id);


--
-- Name: prof prof_pkey; Type: CONSTRAINT; Schema: public; Owner: rhoone
--

ALTER TABLE ONLY public.prof
    ADD CONSTRAINT prof_pkey PRIMARY KEY (id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: rhoone
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- PostgreSQL database dump complete
--

\unrestrict suDpjkF3GdmOSd9Ccz7fCFGnidXd3giU46jYsHZ7WjY6ZI4cUiDIlIJkxsJOUE4

