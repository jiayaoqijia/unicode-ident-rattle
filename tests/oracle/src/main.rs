// Copyright 2026 The unicode-ident-rattle Authors
// SPDX-License-Identifier: GPL-3.0-only

//! Writes the answers of the Rust crate `unicode-ident` 1.0.27 for every character, for the vector test.
//!
//! It takes the path of the file, and creates the folder if need be. The first line has the crate's version of
//! Unicode, as three numbers. Then each of the 1,112,064 characters has one digit, in the order of the code points: 1
//! if it has XID_Start, and 2 more if it has XID_Continue. There is a line break after each 128 digits.

use std::path::Path;
use unicode_ident::{is_xid_continue, is_xid_start, UNICODE_VERSION};

fn main() {
    let Some(path) = std::env::args().nth(1) else {
        eprintln!("name the file to write");
        std::process::exit(2);
    };
    let (major, minor, patch) = UNICODE_VERSION;
    let mut text = format!("{major} {minor} {patch}\n");
    for (i, ch) in ('\0'..=char::MAX).enumerate() {
        if i > 0 && i % 128 == 0 {
            text.push('\n');
        }
        text.push((b'0' + is_xid_start(ch) as u8 + 2 * is_xid_continue(ch) as u8) as char);
    }
    text.push('\n');
    let path = Path::new(&path);
    if let Some(folder) = path.parent() {
        std::fs::create_dir_all(folder).expect("can't create the folder");
    }
    std::fs::write(path, text).expect("can't write the file");
}
