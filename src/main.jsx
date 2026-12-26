import React, { useState, useEffect } from 'react'
import { createRoot } from 'react-dom/client'
import { fallback, fetchPortfolio } from './api.js'
import './base.css'
import './theme.css'

const NAV = ['Home', 'About', 'Skills', 'Projects', 'Education', 'Contact']
const navigation = site => NAV.filter(item => item === 'Home' || site['show_' + item.toLowerCase()])
const webUrl = url => typeof url === 'string' && /^https?:\/\//i.test(url) ? url : ''
function Brand({site, ...props}) { return <a href="#home" className="brand" {...props}>{site.brand}<span>{site.brand_suffix}</span></a> }
function socialLabel(url) {
  try { const u=new URL(url); return u.hostname.replace(/^www\./,'') + u.pathname.replace(/\/$/,'') } catch { return url }
}
const RESUME = import.meta.env.BASE_URL + 'Vinod-Prajapati-Resume.pdf'
function useTheme() {
  const [theme, setTheme] = useState(() => {
    try { return localStorage.getItem('vp-theme') === 'light' ? 'light' : 'dark' } catch { return 'dark' }
  })
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    const meta = document.querySelector('meta[name="theme-color"]')
    if (meta) meta.content = theme === 'light' ? '#f5f7fc' : '#0b1120'
    try { localStorage.setItem('vp-theme', theme) } catch {}
  }, [theme])
  return [theme, () => setTheme(old => old === 'dark' ? 'light' : 'dark')]
}
function usePortfolio() {
  const live = Boolean(import.meta.env.VITE_API_BASE_URL || document.documentElement.dataset.livePortfolio)
  const [data, setData] = useState(live ? null : fallback)
  const [error,setError] = useState(false)
  useEffect(() => {
    const controller = new AbortController()
    const timeout = setTimeout(() => { controller.abort(); if(live) setError(true) }, 10000)
    fetchPortfolio({signal: controller.signal})
      .then(result => { if (!controller.signal.aborted) setData(result) })
      .catch(() => { if (live && !controller.signal.aborted) setError(true) })
      .finally(() => clearTimeout(timeout))
    return () => { controller.abort(); clearTimeout(timeout) }
  }, [])
  return {data,error}
}
function ExternalLink({href, children, className, ...props}) {
  if (!href || !/^https?:\/\//i.test(href)) return null
  return <a className={className} href={href} target="_blank" rel="noopener noreferrer" {...props}>{children}</a>
}
function ResumeButton({profile,className='btn primary'}) {
  return <a className={className} href={webUrl(profile?.resume_url) || RESUME} download><span aria-hidden="true">↓</span> Download Resume</a>
}
function ThemeSwitch({theme,toggle}) {
  const next=theme==='dark'?'Light':'Dark'
  return <button type="button" className="theme-switch" onClick={toggle} title={`Switch to ${next.toLowerCase()} mode`} aria-label={`Switch to ${next.toLowerCase()} mode`}><span aria-hidden="true">{theme==='dark'?'☀':'☾'}</span></button>
}
function Header({theme,toggle,profile,site}) {
  const [open,setOpen]=useState(false)
  useEffect(()=>{const onKey=e=>{if(e.key==='Escape')setOpen(false)};document.addEventListener('keydown',onKey);return()=>document.removeEventListener('keydown',onKey)},[])
  return <header className="header"><nav className="wrap nav" aria-label="Main navigation">
    <Brand site={site} onClick={()=>setOpen(false)}/>
    <div id="navlinks" className={`navlinks${open?' open':''}`}>{navigation(site).map(item=><a key={item} href={'#'+item.toLowerCase()} onClick={()=>setOpen(false)}>{item}</a>)}<div className="mobile-resume"><ResumeButton profile={profile}/></div></div>
    <div className="nav-actions"><ThemeSwitch theme={theme} toggle={toggle}/><ResumeButton profile={profile} className="btn primary nav-resume"/><button type="button" className="menu" onClick={()=>setOpen(!open)} aria-expanded={open} aria-controls="navlinks" aria-label={open?'Close menu':'Open menu'}>☰</button></div>
  </nav></header>
}
function Hero({profile,site}) {
  const words = profile.role.trim().split(/\s+/)
  const lastWord = words.pop()
  const initials = [profile.first_name,profile.last_name].map(name=>name?.[0] || '').join('').toUpperCase()
  const photo = webUrl(profile.photo_url)
  return <section id="home" className="hero"><div className="wrap hero-grid">
    <div className="hero-copy"><div className="greeting">{site.greeting} I'm {profile.first_name}</div>
      <h1>{words.length>0&&<>{words.join(" ")}<br/></>}<span>{lastWord}{lastWord?.endsWith(".")?"":"."}</span></h1><p className="lead">{profile.intro}</p><p className="hero-goal">{profile.hero_goal}</p>
      <div className="actions">{site.show_projects&&<a className="btn primary" href="#projects">Explore My Projects</a>}<ResumeButton profile={profile} className="btn secondary"/>{site.show_contact&&<a className="btn ghost" href="#contact">Contact Me</a>}</div>
      {profile.available&&<div className="availability"><span className="status-dot"/>{profile.availability.map((item,i)=><React.Fragment key={item}>{i>0&&<span className="avail-divider" aria-hidden="true">·</span>}<span>{item}</span></React.Fragment>)}</div>}
    </div>
    <div className="hero-art" aria-label={profile.name+"’s profile"}>
      <div className="orb orb-one"/><div className="orb orb-two"/>
      <div className="profile-panel"><div className="profile-top">{photo?<img className="avatar avatar-photo" src={photo} alt={profile.name}/>:<span className="avatar">{initials}<span>.</span></span>}<div><strong>{profile.name}</strong><p>{profile.role}</p></div></div>
        {profile.highlights.map((item,i)=><div className="profile-line" key={i}><span className="code-symbol">{['</>','{ }','▤'][i%3]}</span><div><strong>{item.title}</strong><small>{item.text}</small></div></div>)}
        <div className="profile-links"><ExternalLink href={profile.github_url}>GitHub</ExternalLink><ExternalLink href={profile.linkedin_url}>LinkedIn</ExternalLink><ExternalLink href={profile.leetcode_url}>LeetCode</ExternalLink></div>
      </div>
    </div>
  </div></section>
}
function SectionHeading({label,title,description}) {
  return <header className="section-head"><div><span className="eyebrow">{label}</span><h2>{title}</h2></div>{description&&<p>{description}</p>}</header>
}
function About({profile,site}) {
  return <section className="section" id="about"><div className="wrap about-layout"><div className="about-heading"><SectionHeading label="About Me" title={site.about_title}/><div className="about-accent"><span>&lt;/&gt;</span><strong>{site.about_accent}</strong></div></div>
    <div className="about-copy">{profile.about.map(paragraph=><p key={paragraph}>{paragraph}</p>)}</div>
  </div></section>
}
function Skills({skills,site}) {
  return <section className="section alternate" id="skills"><div className="wrap"><SectionHeading label="Technical Skills" title={site.skills_title} description={site.skills_description}/>
    <div className="skill-grid">{skills.map(skill=><article className="skill-card" key={skill.title}><span className="skill-icon" aria-hidden="true">{skill.icon}</span><h3>{skill.title}</h3><div className="skill-tags">{skill.items.map(item=><span key={item}>{item}</span>)}</div></article>)}</div>
  </div></section>
}
function ProjectVisual({project}) {
  const finance=project.visual==='finance'
  const screenshot=webUrl(project.image_url)
  if(screenshot) return <div className="project-visual screenshot-preview"><img src={screenshot} alt={project.title+' screenshot'} loading="lazy"/></div>
  return <div className={`project-visual ${finance?'finance':'food'}`} aria-label={project.title+' feature overview'}>
    <div className="project-window"><div className="window-bar"><div className="window-dots"><i/><i/><i/></div><strong>{project.title}</strong></div>
      {finance?<div className="feature-tiles">{project.diagram.map((item,i)=><div className="feature-tile" key={item}><span aria-hidden="true">{['↔','₹','▥','▤'][i%4]}</span>{item}</div>)}</div>
       :<><div className="mini-stat-row">{project.stats.map(stat=><div className="mini-stat" key={stat.label}><strong>{stat.value}</strong><span>{stat.label}</span></div>)}</div><div className="project-flow">{project.diagram.map((step,i)=><React.Fragment key={step}>{i>0&&<i aria-hidden="true"/>}<span>{step}</span></React.Fragment>)}</div></>}
    </div>
  </div>
}
function ProjectCard({project,index}) {
  const [caseOpen,setCaseOpen]=useState(false)
  return <article className="project-card">
    <div className="project-top"><div className="project-summary"><span className="project-index">Project {String(index+1).padStart(2,'0')}</span><h3>{project.title}</h3><h4>{project.subtitle}</h4><p>{project.description}</p>
      <div className="actions"><ExternalLink className="btn primary" href={project.demo_url} aria-label={'Open '+project.title+' live demo'}>Live Demo</ExternalLink><ExternalLink className="btn secondary" href={project.github_url} aria-label={'See '+project.title+' GitHub repository'}>GitHub Repository</ExternalLink></div>
    </div><ProjectVisual project={project}/></div>
    <div className="project-content"><div className="problem-solution"><div><h4>The Problem</h4><p>{project.problem}</p></div><div><h4>The Solution</h4><p>{project.solution}</p></div></div>
    <div className="project-details"><div><h4>Key Features</h4><ul className="feature-list">{project.bullets.map(bullet=><li key={bullet}>{bullet}</li>)}</ul></div><div className="technical"><h4>Tech Stack</h4><div className="skill-tags">{project.stack.map(tag=><span key={tag}>{tag}</span>)}</div><h4 className="learning-heading">Learning Outcomes</h4><p>{project.learning_outcomes}</p></div></div>
    {!!project.case_study?.length&&<div className="case-block"><button className="btn secondary" type="button" aria-expanded={caseOpen} aria-controls={'case-'+project.slug} onClick={()=>setCaseOpen(!caseOpen)}>{caseOpen?'Hide Case Study':'View Case Study'}</button>{caseOpen&&<div className="case-grid" id={'case-'+project.slug}>{project.case_study.map(section=><div key={section.title}><h4>{section.title}</h4><p>{section.text}</p></div>)}</div>}</div>}
    </div>
  </article>
}
function Projects({projects,site}) {
  return <section className="section" id="projects"><div className="wrap"><SectionHeading label="Featured Projects" title={site.projects_title} description={site.projects_description}/><div className="projects">{projects.map((project,index)=><ProjectCard project={project} index={index} key={project.slug}/>)}</div></div></section>
}
function Education({education,site}) {
  return <section className="section alternate" id="education"><div className="wrap"><SectionHeading label="Education" title={site.education_title}/><div className="education-grid">{education.map(school=><article className="education-card" key={school.degree}><span className="education-date">{school.years}</span><h3>{school.degree}</h3><p>{school.institution}</p>{school.detail&&<p className="education-detail">{school.detail}</p>}</article>)}</div></div></section>
}
function Objective({profile,site}) {
  return <section className="section" id="career"><div className="wrap objective-grid"><div><SectionHeading label="Career Objective" title={site.career_title}/><p className="objective-copy">{profile.objective}</p></div><div className="role-panel"><h3>Roles I'm Interested In</h3><div className="role-grid">{profile.roles.map(role=><span key={role}>{role}</span>)}</div></div></div></section>
}
function Contact({profile,site}) {
  const [prepared,setPrepared]=useState(false)
  function submit(e){
    e.preventDefault()
    const data=new FormData(e.currentTarget)
    const body=`Name: ${data.get('name')}\nEmail: ${data.get('email')}\n\n${data.get('message')}`
    window.location.href=`mailto:${profile.email}?subject=${encodeURIComponent(data.get('subject'))}&body=${encodeURIComponent(body)}`
    setPrepared(true)
  }
  return <section className="section contact-section" id="contact"><div className="wrap"><SectionHeading label="Contact" title={site.contact_title}/><div className="contact-grid"><div className="contact-info"><p>{profile.contact_summary}</p><p>{profile.contact_invitation}</p><dl className="contact-list"><div><dt>Email</dt><dd><a href={'mailto:'+profile.email}>{profile.email}</a></dd></div><div><dt>Location</dt><dd>{profile.location}</dd></div>{profile.github_url&&<div><dt>GitHub</dt><dd><ExternalLink href={profile.github_url}>{socialLabel(profile.github_url)}</ExternalLink></dd></div>}{profile.linkedin_url&&<div><dt>LinkedIn</dt><dd><ExternalLink href={profile.linkedin_url}>{socialLabel(profile.linkedin_url)}</ExternalLink></dd></div>}</dl></div>
    <form className="contact-form" onSubmit={submit}><h3>Send Me a Message</h3><div className="form-row"><label>Your Name<input name="name" autoComplete="name" required maxLength={100} placeholder="Your name"/></label><label>Email Address<input name="email" type="email" autoComplete="email" required maxLength={160} placeholder="you@example.com"/></label></div><label>Subject<input name="subject" required maxLength={160} placeholder="Job opportunity or project idea"/></label><label>Your Message<textarea name="message" required maxLength={2500} rows={5} placeholder="Tell me more..."/></label><button className="btn primary send-btn" type="submit">Send Message</button><p className="form-note">Opens your email app with the message ready to send. No information is stored here.</p>{prepared&&<p className="form-status" role="status">Check your email app for the prepared draft. If it did not open, use the email address shown to get in touch.</p>}</form></div></div></section>
}
function Footer({profile,site}) {
  return <footer className="footer"><div className="wrap"><div className="footer-top"><div><Brand site={site}/><strong>{site.footer_tagline}</strong><p>{site.footer_description}</p></div><div className="footer-links"><nav aria-label="Footer navigation">{navigation(site).filter(label=>label!=='Education').map(label=><a key={label} href={'#'+label.toLowerCase()}>{label}</a>)}</nav><div><ExternalLink href={profile.github_url}>GitHub</ExternalLink><ExternalLink href={profile.linkedin_url}>LinkedIn</ExternalLink><a href={'mailto:'+profile.email}>Email</a></div></div></div><div className="footer-bottom"><span>Designed &amp; Developed by {profile.first_name}.</span><span>© {new Date().getFullYear()} {profile.first_name}. All rights reserved.</span></div></div></footer>
}
function App(){
  const [theme,toggle]=useTheme()
  const {data,error}=usePortfolio()
  useEffect(()=>{
    if(!data) return
    document.title=data.profile.name+' | '+data.profile.role
    const meta=document.querySelector('meta[name="description"]')
    if(meta) meta.content=data.site.seo_description
  },[data])
  if(!data) return <main className="loading-screen"><h1>{error?"Portfolio temporarily unavailable":"Loading portfolio…"}</h1>{error&&<><p>Please try again in a moment.</p><button className="btn primary" onClick={()=>window.location.reload()}>Retry</button></>}</main>
  const {profile,projects,skills,education,site}=data
  return <><Header theme={theme} toggle={toggle} profile={profile} site={site}/><main><Hero profile={profile} site={site}/>{site.show_about&&<About profile={profile} site={site}/>} {site.show_skills&&<Skills skills={skills} site={site}/>} {site.show_projects&&<Projects projects={projects} site={site}/>} {site.show_education&&<Education education={education} site={site}/>} {site.show_career&&<Objective profile={profile} site={site}/>} {site.show_contact&&<Contact profile={profile} site={site}/>}</main><Footer profile={profile} site={site}/></>
}
createRoot(document.getElementById('root')).render(<App/>)
