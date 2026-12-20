// Copyright 2026 The unicode-ident-rattle Authors
// SPDX-License-Identifier: GPL-3.0-only

// Reads the file named on the command line, which tests/oracle wrote, and compares the answers for every character.
// The first lines of tests/oracle say what is in it.

use unicode_ident::{is_xid_continue, is_xid_start, UNICODE_VERSION};

fn main() {
    let path = match std::env::args().nth(1) {
        Some(path) => path,
        None => {
            println!("name the file that tests/oracle wrote");
            std::process::exit(2);
        }
    };
    let data = match std::fs::read(&path) {
        Ok(data) => data,
        Err(error) => {
            println!("can't read {}: {}", path, error);
            std::process::exit(2);
        }
    };
    let version = format!("{} {} {}\n", UNICODE_VERSION.0, UNICODE_VERSION.1, UNICODE_VERSION.2);
    if !data.starts_with(version.as_bytes()) {
        println!("the crate has another version of Unicode");
        std::process::exit(1);
    }

    let mut at = version.len();
    let (mut characters, mut starts, mut continues, mut failed) = (0, 0, 0, 0);
    for code in 0..0x110000 {
        let ch = match char::from_u32(code) {
            Some(ch) => ch,
            None => continue,
        };
        if at < data.len() && data[at] == b'\n' {
            at += 1;
        }
        if at >= data.len() {
            println!("the file ends before U+{:04X}", code);
            std::process::exit(1);
        }
        let (start, goes_on) = (is_xid_start(ch), is_xid_continue(ch));
        if data[at] != b'0' + start as u8 + 2 * goes_on as u8 {
            println!("U+{:04X}: start {}, continue {}, but the file has {}", code, start, goes_on, data[at] as char);
            failed += 1;
        }
        at += 1;
        characters += 1;
        starts += start as usize;
        continues += goes_on as usize;
    }
    if at + 1 != data.len() {
        println!("the file goes on after the last character");
        failed += 1;
    }
    println!("{} characters, {} of them XID_Start and {} XID_Continue", characters, starts, continues);
    println!("{} differ from the Rust crate", failed);
    if failed > 0 {
        std::process::exit(1);
    }
}
